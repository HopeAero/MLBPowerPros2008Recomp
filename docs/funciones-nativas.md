# Funciones nativas del recomp

Generado por `tools/native_catalog.py` (no editar a mano). Cada fila es una función del juego que el recomp no ejecuta traducida sino con código nativo propio, y su nombre en el decomp, para que un port hecho desde el decomp al 100 % sepa qué volver a aplicar como capa propia (el decomp se queda fiel byte a byte; estos cambios nunca van en sus fuentes).

- **Plataforma:** reemplazos del SDK y del hardware de Wii (sistema, gráficos, audio, disco, mandos); un port a PC los necesita igual, con otra implementación.
- **Misma lógica:** funciones del juego que hacen lo mismo que el original, solo que en nativo (velocidad); un port desde el decomp puede usar el C original.
- **Juego:** cambios de comportamiento y mejoras (temporadas largas, draft, Arrange, opciones...); en un port desde el decomp serían parches sobre el C.
- **Decomp:** porcentaje del informe de objdiff (puede ir atrasado respecto de las fuentes).

Total: 592 funciones nativas y 85 constantes cambiadas al traducir.

## Juego: cambios y mejoras (310)

### `hle/mlb/action_replay/ar_805ED0F0.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x805ED0F0 is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x805ED0F0` | `fn_1_77A9C` | 100.0 | `MLB_ActionReplay_805ED0F0` | 16 |  |

### `hle/mlb/action_replay/ar_805ED208.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x805ED208 is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x805ED208` | `fn_1_77BB4` | 100.0 | `MLB_ActionReplay_805ED208` | 16 |  |

### `hle/mlb/action_replay/ar_805ED230.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x805ED230 is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x805ED230` | `fn_1_77BDC` | 100.0 | `MLB_ActionReplay_805ED230` | 16 |  |

### `hle/mlb/action_replay/ar_805ED2A0.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x805ED2A0 is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x805ED2A0` | `fn_1_77C4C` | 100.0 | `MLB_ActionReplay_805ED2A0` | 16 |  |

### `hle/mlb/action_replay/ar_805FF738.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x805FF738 is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x805FF738` | `fn_1_8A0E4` |  | `MLB_ActionReplay_805FF738` | 16 |  |

### `hle/mlb/action_replay/ar_8061701C.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x8061701C is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8061701C` | `fn_1_A19C8` |  | `MLB_ActionReplay_8061701C` | 16 |  |

### `hle/mlb/action_replay/ar_80641E2C.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x80641E2C is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80641E2C` | `fn_1_CC7D8` | 100.0 | `MLB_ActionReplay_80641E2C` | 16 |  |

### `hle/mlb/action_replay/ar_80641E48.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x80641E48 is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80641E48` | `fn_1_CC7F4` | 100.0 | `MLB_ActionReplay_80641E48` | 16 |  |

### `hle/mlb/action_replay/ar_80641EB8.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x80641EB8 is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80641EB8` | `fn_1_CC864` | 100.0 | `MLB_ActionReplay_80641EB8` | 16 |  |

### `hle/mlb/action_replay/ar_8073EF40.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x8073EF40 is rewritten by Successful Workout (5/5); while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8073EF40` | `fn_1_1C98EC` |  | `MLB_ActionReplay_8073EF40` | 16 |  |

### `hle/mlb/action_replay/ar_8074D30C.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x8074D30C is rewritten by the event codes: the event picker; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8074D30C` | `fn_1_1D7CB8` |  | `MLB_ActionReplay_8074D30C` | 16 |  |

### `hle/mlb/action_replay/ar_80750C44.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x80750C44 is rewritten by Always Star, Always Sparkplug, Always Lucky; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80750C44` | `fn_1_1DB5F0` |  | `MLB_ActionReplay_80750C44` | 16 |  |

### `hle/mlb/action_replay/ar_80751B14.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x80751B14 is rewritten by Mysterious Stone + Always Lucky + Focus Stone 2; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80751B14` | `fn_1_1DC4C0` |  | `MLB_ActionReplay_80751B14` | 16 |  |

### `hle/mlb/action_replay/ar_8075AD7C.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x8075AD7C is rewritten by Always Genius; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8075AD7C` | `fn_1_1E5728` |  | `MLB_ActionReplay_8075AD7C` | 16 |  |

### `hle/mlb/action_replay/ar_80762E4C.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x80762E4C is rewritten by the Surprise Bag codes; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80762E4C` | `fn_1_1ED7F8` | 100.0 | `MLB_ActionReplay_80762E4C` | 16 |  |

### `hle/mlb/action_replay/ar_8076627C.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x8076627C is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8076627C` | `fn_1_1F0C28` |  | `MLB_ActionReplay_8076627C` | 16 |  |

### `hle/mlb/action_replay/ar_8077B728.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x8077B728 is rewritten by Gamble Always Wins; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8077B728` | `fn_1_2060D4` |  | `MLB_ActionReplay_8077B728` | 16 |  |

### `hle/mlb/action_replay/ar_80783FE8.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x80783FE8 is rewritten by Gamble Always Wins; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80783FE8` | `fn_1_20E994` |  | `MLB_ActionReplay_80783FE8` | 16 |  |

### `hle/mlb/action_replay/ar_807BBB28.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x807BBB28 is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x807BBB28` | `fn_1_2464D4` | 100.0 | `MLB_ActionReplay_807BBB28` | 16 |  |

### `hle/mlb/action_replay/ar_8082D7F8.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x8082D7F8 is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8082D7F8` | `fn_1_2B81A4` | 100.0 | `MLB_ActionReplay_8082D7F8` | 16 |  |

### `hle/mlb/action_replay/ar_8082D820.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x8082D820 is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8082D820` | `fn_1_2B81CC` | 100.0 | `MLB_ActionReplay_8082D820` | 16 |  |

### `hle/mlb/action_replay/ar_8082D844.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x8082D844 is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8082D844` | `fn_1_2B81F0` | 100.0 | `MLB_ActionReplay_8082D844` | 16 |  |

### `hle/mlb/action_replay/ar_8085FD98.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x8085FD98 is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8085FD98` | `fn_1_2EA744` | 100.0 | `MLB_ActionReplay_8085FD98` | 16 |  |

### `hle/mlb/action_replay/ar_80A1D220.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x80A1D220 is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80A1D220` | `fn_1_4A7BCC` |  | `MLB_ActionReplay_80A1D220` | 16 |  |

### `hle/mlb/action_replay/ar_80A233E8.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x80A233E8 is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80A233E8` | `fn_1_4ADD94` |  | `MLB_ActionReplay_80A233E8` | 16 |  |

### `hle/mlb/action_replay/ar_80B76A9C.cpp` (1)

the Action Replay code sheet on PC (ar_interp.h). 0x80B76A9C is rewritten by Pitch Speed; while an enabled code does it, the function runs through the interpreter.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80B76A9C` | `fn_1_601448` |  | `MLB_ActionReplay_80B76A9C` | 16 |  |

### `hle/mlb/arrange_marks.cpp` (47)

Custom PNG marks for Arrange teams ([arrange] custom_marks): the Team Mark list of the Arrange team creator ("Please set the team's mark", vtable 0x80D3D4B0) gets the user's PNG files after its 38 game marks, as cells of its own kind (pack 0x929 cell picture, the game's team-name text widget for the name), chosen with the game's cursor, sounds and confirm, previewed in its TEAM MARK box. Addresses and evidence: docs/ingenieria-inversa.md (Arrange teams; custom marks and logos).  - A custom mark is a virtual mark index >= 38 (markIndexFor). It is never written to the team record: +0x17 keeps th...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8000C330` | `fn_8000C330` | 100.0 | `MLB_ArrangeMatchMarkTexture_8000C330` | 2133 |  |
| `0x8000C3E0` | `fn_8000C3E0` |  | `MLB_ArrangeMatchMarkPalette_8000C3E0` | 2143 |  |
| `0x8059AA90` | `fn_1_2543C` | 100.0 | `MLB_ArrangeLegendDestroy_8059AA90` | 2073 | Mark legend destructor (vt +0x08 of 0x80D3BDF4, 0x8059AA90): our name goes first. |
| `0x8059AB98` | `fn_1_25544` | 100.0 | `MLB_ArrangeMarkLegend_8059AB98` | 2055 | Team Name/Mark legend 0x8059AB98(label, record): the custom mark's list name instead of the game mark's name picture. |
| `0x8059CD60` | `fn_1_2770C` | 100.0 | `MLB_ArrangeSlotsClear_8059CD60` | 1451 |  |
| `0x8059CE4C` | `fn_1_277F8` |  | `MLB_ArrangeSlotSaveAs_8059CE4C` | 1445 |  |
| `0x8059E2E8` | `fn_1_28C94` |  | `MLB_ArrangeSlotCopy_8059E2E8` | 1422 | H7: every path that rewrites a slot. COPY 0x8059E2E8(from id, to id); DELETE 0x8059EC78(slot); create from a base team 0x8059ECC4(id, base); Season "Save as Arrange Team" 0x8059CE4C(id, team); new game 0x8059CD60() (all 32); "Reset to Base Team" 0x805BC394 (the edited slot). |
| `0x8059EC78` | `fn_1_29624` | 100.0 | `MLB_ArrangeSlotDelete_8059EC78` | 1430 |  |
| `0x8059ECC4` | `fn_1_29670` |  | `MLB_ArrangeSlotCreate_8059ECC4` | 1437 |  |
| `0x8059EE10` | `fn_1_297BC` |  | `MLB_ArrangeRecordKeep_8059EE10` | 1345 | "Cancel" copies of the edited record (0x8102FB78 + i * 0x38): save, restore and "changed?" also cover the slot's choice, which the record alone does not show. |
| `0x8059EF94` | `fn_1_29940` | 100.0 | `MLB_ArrangeRecordChanged_8059EF94` | 1369 |  |
| `0x8059EFE0` | `fn_1_2998C` |  | `MLB_ArrangeRecordRestore_8059EFE0` | 1355 |  |
| `0x805A263C` | `fn_1_2CFE8` | 98.3 | `MLB_ArrangeSlotsUnpack_805A263C` | 1412 |  |
| `0x805B7CB4` | `fn_1_42660` | 100.0 | `MLB_ArrangeLogoDestroy_805B7CB4` | 1848 |  |
| `0x805B7D68` | `fn_1_42714` | 100.0 | `MLB_ArrangeLogoRelease_805B7D68` | 1834 | Logo Text release (vt +0x18) and destructor (vt +0x08): the row and the sprite go first. |
| `0x805B7ED0` | `fn_1_4287C` | 100.0 | `MLB_ArrangeLogoPreload_805B7ED0` | 1759 | Logo Text pack set (vt +0x24): the game's packs and the list cell's (0x929), when there is a row (logos in the folder, or a logo chosen before). |
| `0x805B7FEC` | `fn_1_42998` | 100.0 | `MLB_ArrangeLogoInput_805B7FEC` | 1794 |  |
| `0x805B87CC` | `fn_1_43178` | 100.0 | `MLB_ArrangeLogoConfirm_805B87CC` | 1821 | Logo Text confirm (vt +0xF4): a custom logo goes to the slot's choice and the record keeps its letters and flags; the letter logo is the game's confirm and clears the choice. |
| `0x805B8838` | `fn_1_431E4` |  | `MLB_ArrangeLogoBuild_805B8838` | 1770 | Logo Text build (vt +0xE8): the game's screen, then the logo row and the preview sprite. |
| `0x805B8CE4` | `fn_1_43690` | 100.0 | `MLB_ArrangeLogoStart_805B8CE4` | 1785 | Logo Text start (vt +0xEC: the preview from the record, the keyboard from the letters): the row starts on the slot's logo choice. |
| `0x805B8E98` | `fn_1_43844` | 100.0 | `MLB_ArrangeLogoCursor_805B8E98` | 1806 | Logo Text side cursor (vt +0xF0): on the logo row it frames the row. |
| `0x805B9F14` | `fn_1_448C0` | 100.0 | `MLB_ArrangeLettersDestroy_805B9F14` | 2004 | Letters widget destructor (vt +0x08, 0x805B9F14): our logo sprite goes first. |
| `0x805BC394` | `fn_1_46D40` | 86.2 | `MLB_ArrangeResetToBase_805BC394` | 1458 |  |
| `0x805BCAC0` | `fn_1_4746C` | 100.0 | `MLB_ArrangeMarkDestroy_805BCAC0` | 1229 |  |
| `0x805BCBF8` | `fn_1_475A4` |  | `MLB_ArrangeMarkRelease_805BCBF8` | 1216 | Team Mark screen release (vt +0x18) and destructor (vt +0x08): the custom cells and names go first. |
| `0x805BCEE8` | `fn_1_47894` |  | `MLB_ArrangeMarkInput_805BCEE8` | 1157 |  |
| `0x805BD1E4` | `fn_1_47B90` | 100.0 | `MLB_ArrangeMarkConfirm_805BD1E4` | 1203 | 0x805BD1E4 (vt +0xDC), confirm: a game mark as the game does (and the slot's custom mark is cleared); a custom mark sets only the 0x02 flag and the choice, +0x17/+0x18 keep the game mark. |
| `0x805BD28C` | `fn_1_47C38` | 100.0 | `MLB_ArrangeMarkDown_805BD28C` | 1148 | 0x805BD28C: one row down, scrolling at the 11th visible row; the game's limits are 19 rows. |
| `0x805BD300` | `fn_1_47CAC` |  | `MLB_ArrangeMarkList_805BD300` | 1124 | Team Mark list: build (0x805BD300, called by vt +0x30), refresh, cursor down, input (vt +0x38). |
| `0x805BDCE0` | `fn_1_4868C` |  | `MLB_ArrangeMarkRefresh_805BDCE0` | 1133 |  |
| `0x805BE158` | `fn_1_48B04` | 100.0 | `MLB_ArrangeMarkSelected_805BE158` | 1168 | 0x805BE158: the mark under the cursor; a custom entry answers its virtual index. |
| `0x805BE15C` | `fn_1_48B08` | 100.0 | `MLB_ArrangeMarkColour_805BE15C` | 1176 | 0x805BE15C: the colour (A-D); a custom mark has none. |
| `0x805BE408` | `fn_1_48DB4` |  | `MLB_ArrangeMarkWidgetNew_805BE408` | 1248 | Mark widget: create (0x805BE408(parent, mark)) and change (0x805BE664(widget, mark)). A virtual index is set up with a fallback game mark (the widget's previous one, else the edited team's), then gets the custom texture; when the file is unusable the fallback stays. |
| `0x805BE664` | `fn_1_49010` | 97.4 | `MLB_ArrangeMarkWidgetSet_805BE664` | 1264 |  |
| `0x805BE7FC` | `fn_1_491A8` | 100.0 | `MLB_ArrangeFlagDestroy_805BE7FC` | 2087 | Team flag destructor (vt +0x08 of 0x80D3D960, 0x805BE7FC): the flag's custom icon block goes after it (the flag's image node points at the block until the flag is gone). |
| `0x805BEFB8` | `fn_1_49964` | 100.0 | `MLB_ArrangeFlagMark_805BEFB8` | 1285 | Team-flag mark icon 0x805BEFB8(flag, mark): the game ignores marks over 37 (it left the last game mark under the cursor on the list's TEAM FLAG). A custom mark (the Team Mark list's preview) is set up as the edited team's game mark, then shows its own icon without the initial (FlagIcon). |
| `0x805BF048` | `fn_1_499F4` |  | `MLB_ArrangeFlagColour_805BF048` | 1888 | Flag palette 0x805BF048(flag, colour): a custom icon has its own palette and no colours (the game would point the icon back at its palette list +0x4E0). |
| `0x805BFA58` | `fn_1_4A404` |  | `MLB_ArrangeFlagSlot_805BFA58` | 1868 | Team flag by slot (0x805BFA58(flag, slot)) and by record (0x805BFB74(flag, record)): the slot list, the Exhibition grid, the lineups, Team Name/Mark (icons 0x807B34FC / 0x807B336C modes 1 and 4). |
| `0x805BFB74` | `fn_1_4A520` | 100.0 | `MLB_ArrangeFlagRecord_805BFB74` | 1879 |  |
| `0x805C1840` | `fn_1_4C1EC` |  | `MLB_ArrangeTeamNameMarkBuild_805C1840` | 1315 |  |
| `0x805C2340` | `fn_1_4CCEC` |  | `MLB_ArrangeTeamNameMark_805C2340` | 1333 | Team Name/Mark refresh (0x805C2340): with a custom mark, the "COLOR" A-D label and its "no colour" counterpart are hidden, as the game does for its marks without colours (> 0x17). |
| `0x805C6A98` | `fn_1_51444` | 100.0 | `MLB_ArrangeFieldLetter_805C6A98` | 1905 | TEAM FLAG field by record (0x805C6BCC(field, record); 0x805C6B58(field, slot) calls it for a team with its own flag): the icon instead of the initial. 0x805C6A98(field, letter, colour) sets a letter: the sprite gets its own scale back first. |
| `0x805C6BCC` | `fn_1_51578` | 100.0 | `MLB_ArrangeFieldRecord_805C6BCC` | 1916 |  |
| `0x807B336C` | `fn_1_23DD18` |  | `MLB_ArrangeIconRecord_807B336C` | 1949 |  |
| `0x807B34FC` | `fn_1_23DEA8` |  | `MLB_ArrangeIconSlot_807B34FC` | 1941 |  |
| `0x807B5118` | `fn_1_23FAC4` | 100.0 | `MLB_ArrangeLogoSlot_807B5118` | 1984 |  |
| `0x807B5184` | `fn_1_23FB30` | 100.0 | `MLB_ArrangeLogoSlotWidget_807B5184` | 1987 |  |

### `hle/mlb/arrange_stadium.cpp` (9)

home stadiums added by mods for Arrange teams, in Season mode.  Arrange › Original Team › HOME STADIUM (scene 0x5C, class vtable 0x80D3DE58; the same class serves MLB Life's Expansion Team) lists the 30 MLB stadiums and the unlocked originals in a 2-column grid of 38 cells (docs/ingenieria-inversa.md, "Estadio de casa en Temporada y pantalla HOME STADIUM de Arrange"). Here the stadiums of the enabled mods take the free cells after the game's, each as its base stadium number, so the team record keeps a number the game knows (+0x1A: rain, dimensions, menus and saves read it). Which mod a slot pi...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8059B488` | `fn_1_25E34` | 100.0 | `MLB_TeamStadiumName_8059B488` | 520 | 0x8059B488 (widget, stadium): the TEAM STADIUM line of Original Team (scene 0x53; its only caller, 0x805BBD84, passes the edited slot's record +0x1A). The game clears the name node (+0xE8, 0x8001DF2C) and loads the stadium's name picture of pack 0x93B; a slot with a mod stadium (whose base is that number) gets the mod's name instead. |
| `0x805C6DC4` | `fn_1_51770` | 100.0 | `MLB_HomeStadiumCtor_805C6DC4` | 399 | 0x805C6DC4: HOME STADIUM's constructor. After the game's list, the mod stadiums that fit. |
| `0x805C71C0` | `fn_1_51B6C` | 100.0 | `MLB_HomeStadiumDtor_805C71C0` | 602 | 0x805C71C0 (screen, flags): HOME STADIUM's destructor. After a Success team's edit the editing slot goes back. |
| `0x805C74C0` | `fn_1_51E6C` | 100.0 | `MLB_HomeStadiumEnter_805C74C0` | 658 | 0x805C74C0: the screen's entry. The game puts the cursor on the first cell holding the record's stadium (+0x1A); a team with a mod stadium starts on the mod's cell instead: the cursor goes there first and the game's search is kept from moving it again (the record reads 0 meanwhile, a number no cell holds). |
| `0x805C783C` | `fn_1_521E8` | 100.0 | `MLB_HomeStadiumUpdate_805C783C` | 691 | 0x805C783C: the screen's update. A (state 2, not scrolling) confirms the cell under the cursor: the game writes its number into the record; the slot's choice records whether it is a mod's. |
| `0x805C7D78` | `fn_1_52724` | 100.0 | `MLB_HomeStadiumBuild_805C7D78` | 447 |  |
| `0x805C861C` | `fn_1_52FC8` | 100.0 | `MLB_HomeStadiumPhoto_805C861C` | 493 | 0x805C861C (screen, number, force): the photo of the stadium under the cursor. The game's: when the resource manager is idle, request the stadium's menu pack once (+0x52E8 + number), then draw it once loaded unless it is the one shown (+0x5310). A mod cell does the same with the mod's menu pack. |
| `0x80BE0830` | `fn_1_66B1DC` | 100.0 | `MLB_TeamEntryEnter_80BE0830` | 588 | 0x80BE0830 (scene): Team Entry's entry; its help bar gets the X entry. Back from a Success team's HOME STADIUM, the swaps made before go in again the way the game makes one (0x80BE1070: the slot at +0x2D80 into the place under the league grid's cursor +0x2BA8). |
| `0x80BE0C48` | `fn_1_66B5F4` |  | `MLB_TeamEntryBrowse_80BE0C48` | 559 | 0x80BE0C48 (scene): Team Entry's browsing of the lower grid (the Arrange teams, then the Success teams), called through the scene's state pointer. X on a Success team opens HOME STADIUM for it the way Original Team does (scene->vfC0(0x5C, 0), then the exit state 7), on the fake slot; HOME STADIUM goes back to Team Entry (0x1A1). |

### `hle/mlb/arrange_uniforms.cpp` (16)

Imported uniforms for Arrange teams ([arrange] custom_uniforms): a team that chose an imported uniform (a .ppu baked by Uniform Studio, in UserData/arrange/uniforms/<folder>) wears it natively wherever the game draws that team. Addresses and evidence: docs/ingenieria-inversa.md ("Uniforme importado: ganchos verificados G1-G4") and local/analysis/arrange/uniform/{re.md,spike/spike.md}.  Design (verified in-game by Task 1): - The character composes its body per character at 0x806CC2EC from its own slots: body texture char+0x8C, body palette char+0x9C; cap char+0x11C/+0x14C, helmet char+0x12C/+0x...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x805A83F0` | `fn_1_32D9C` | 100.0 | `MLB_ArrangeUniformEditorMap_805A83F0` | 875 | 0x805A83F0(record): the editor / Original Team path composes idx 0 (home) and 1 (away) of `record`. |
| `0x805C8CE8` | `fn_1_53694` |  | `MLB_ArrangeUniformLineTypeBuild_805C8CE8` | 958 | 0x805C8CE8 (LINE TYPE window, vt +0x60 build): the list takes 3 + N entries on one line, and each cell gets two name lines; the label text sits beside the type label. |
| `0x805C8F28` | `fn_1_538D4` | 100.0 | `MLB_ArrangeUniformLineTypeRefresh_805C8F28` | 972 | 0x805C8F28 (LINE TYPE window refresh; also reached through its interface thunk 0x805CCF70): an imported index is drawn as its page's cell, the game placing the cursor box itself. |
| `0x805C9EF4` | `fn_1_548A0` | 100.0 | `MLB_ArrangeUniformScreenDtor_805C9EF4` | 1074 | 0x805C9EF4 (vt +0x08): the screen is destroyed; our text nodes go first (the game's node destructor does not delete children it did not mark, docs: «Nodos de pantalla»). |
| `0x805CA37C` | `fn_1_54D28` | 100.0 | `MLB_ArrangeUniformScreenBuild_805CA37C` | 937 | 0x805CA37C (vt +0x30): before the game builds the screen (and its LINE TYPE window), list the imported uniforms and start the working copy on the slot's saved choice. |
| `0x805CACC8` | `fn_1_55674` |  | `MLB_ArrangeUniformWindowOpen_805CACC8` | 990 | 0x805CACC8: a row's window opens. For LINE TYPE, remember the side's uniform (for B) and start the cursor on it when it is an imported one (the game starts it on the line type). |
| `0x805CAF4C` | `fn_1_558F8` |  | `MLB_ArrangeUniformWindowA_805CAF4C` | 1026 |  |
| `0x805CB064` | `fn_1_55A10` | 100.0 | `MLB_ArrangeUniformWindowB_805CB064` | 1034 | 0x805CB064: B in a window. The game restores the side's bytes; we restore its pending uniform. |
| `0x805CB0BC` | `fn_1_55A68` | 100.0 | `MLB_ArrangeUniformWindowMove_805CB0BC` | 1023 |  |
| `0x805CB1F4` | `fn_1_55BA0` | 100.0 | `MLB_ArrangeUniformScreenConfirm_805CB1F4` | 1058 | 0x805CB1F4 (vt +0xDC): OK. The working copy goes to the slot's choice (the game still writes the record's backup bytes and flags as usual). |
| `0x805CC0F8` | `fn_1_56AA4` | 100.0 | `MLB_ArrangeUniformScreenOpen_805CC0F8` | 1045 | 0x805CC0F8: open / reload from the slot. The working copy starts on the slot's saved choice. |
| `0x806BD8D0` | `fn_1_14827C` | 100.0 | `MLB_ArrangeUniformManagerFree_806BD8D0` | 902 | 0x806BD8D0: the manager is destroyed; forget the map. |
| `0x806BD974` | `fn_1_148320` |  | `MLB_ArrangeUniformManagerLoad_806BD974` | 895 | 0x806BD974(manager, mode): the manager is (re)loaded; forget the previous idx->folder map. |
| `0x806C10FC` | `fn_1_14BAA8` | 100.0 | `MLB_ArrangeUniformMatchMap_806C10FC` | 888 | 0x806C10FC(idx, bytes, initial): match / exhibition fill of one manager idx from a record's home (record+0x1C) or away (record+0x26) uniform bytes. |
| `0x806CD258` | `fn_1_157C04` |  | `MLB_ArrangeUniformNumber_806CD258` | 850 | 0x806CD258(compose): draws the shirt number on the body being composed, from fixed tables in MEM1: back number rects 0x810337A8 (6 x 16 bytes: 3 digits, 2 digits, 1 digit) and chest rects 0x810334A8 (6 tables x 8 positions x 16 bytes), each {x0, y0, x1, y1} as floats in body-atlas pixels (docs: «El número del uniforme»). For a character wearing an imported uniform with a number layout, those rects are moved (and the back ones scaled about the block's centre, 96, 104) just for this call and put back right after; every other character draws the game's own numbers. |
| `0x806DEFAC` | `fn_1_169958` |  | `MLB_ArrangeUniformFillSlots_806DEFAC` | 810 | 0x806DEFAC(char): the game fills the character's texture / palette slots from its uniform descriptor (char+0x1BC0). After it, overwrite body / cap / helmet / chest if the descriptor's manager idx has a chosen imported uniform. Hooked here, not at 0x806DC9E8(char, desc): that one only stores the descriptor and, while the character is not ready (+0x1BD5 == 0), marks it pending (+0x1BC6 = 1); the slots are filled later, by this function, from another path (0x806BF728, 0x806BFA18, 0x806DCFB4), which overwrote anything written right after 0x806DC9E8 (seen in game: Original Team showed the game uniform after OK although the apply had run). |

### `hle/mlb/button_icons.cpp` (5)

the game's button prompts with the player's controller ([ui] button_icons; include/button_icons.h has the decisions and the RE). One native on the icon chooser 0x805D4DE0 (button, controller type, alt), which all the game's prompts go through (0x805D4D90 with 45 callers, 0x805D4D00 with 26, 0x805D4BF4): for a GameCube pad (type 3, what a PC controller is to the game) and PlayStation or Xbox icons, it returns fn_8001D980(0x1F, icon) itself instead of the game's table entry: - PlayStation: the PS2 icon SURFs still in env_common.pack (pack 0x1F, loaded with the game; read from the player's disc, ...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x805D4DE0` | `fn_1_5F78C` |  | `MLB_ButtonIcon_805D4DE0` | 749 | 0x805D4DE0 (fn_1_5F78C): r3 logical button 0..22, r4 the channel's controller type (3 GameCube, 2 Classic, 1 Wii Remote + Nunchuk, 0 Wii Remote alone), r5 alt; returns fn_8001D980(0x1F, SURF). |
| `0x80608B40` | `fn_1_934EC` |  | `MLB_MatchHud_80608B40` | 802 |  |
| `0x8060C5B4` | `fn_1_96F60` |  | `MLB_FieldingShift_8060C5B4` | 785 | 0x8060C5B4 (fn_1_96F60): builds the FIELDING SHIFT help of a match (r3). Only this panel uses the GameCube panel's SURF: it stays on our picture until the next build. |
| `0x8062F250` | `fn_1_B9BFC` |  | `MLB_RunnerBoxes_8062F250` | 819 |  |
| `0x80828DAC` | `fn_1_2B3758` |  | `MLB_ControllerNotice_80828DAC` | 772 | 0x80828DAC (fn_1_2B3758): builds a controller panel (r3): the "controller detected" notice and the pause menu's CONTROLLER screen (both show the picture). Its sprite set takes the picture while it is built (checked: restored right after, the CONTROLLER screen still shows ours), so the SURF is the game's again afterwards. |

### `hle/mlb/callnames_natives.cpp` (15)

Phrase id -> bank / local index with the ranges of the callname banks grown (callnames.h). With no callname mod the answers are the original's for every id (callnames_tests.cpp checks all of them).

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8003B398` | `fn_8003B398` |  | `MLB_VoicePhraseBank_8003B398` | 12 |  |
| `0x8003B530` | `fn_8003B530` | 100.0 | `MLB_VoicePhraseLocal_8003B530` | 17 |  |
| `0x80659C98` | `fn_1_E4644` |  | `MLB_VoiceExcited_80659C98` | 111 |  |
| `0x80659DE8` | `fn_1_E4794` |  | `MLB_VoiceRemapKey_80659DE8` | 106 | The commentary's voice-key converters (callnames.h): the original's answers, and a callname's too. |
| `0x80659F70` | `fn_1_E491C` |  | `MLB_VoiceColourName_80659F70` | 116 |  |
| `0x8065A14C` | `fn_1_E4AF8` | 100.0 | `MLB_VoiceVariant_8065A14C` | 121 |  |
| `0x807EDF4C` | `fn_1_2788F8` |  | `MLB_VoiceNameByKey_807EDF4C` | 56 |  |
| `0x807EE0C8` | `fn_1_278A74` |  | `MLB_VoiceListOfKey_807EE0C8` | 63 |  |
| `0x807EE200` | `fn_1_278BAC` | 100.0 | `MLB_VoiceLetterStartB_807EE200` | 70 |  |
| `0x807EE240` | `fn_1_278BEC` | 100.0 | `MLB_VoiceKeyB_807EE240` | 76 |  |
| `0x807EE280` | `fn_1_278C2C` | 100.0 | `MLB_VoiceCountB_807EE280` | 79 |  |
| `0x807EE288` | `fn_1_278C34` | 100.0 | `MLB_VoiceNameB_807EE288` | 85 |  |
| `0x807EE2D0` | `fn_1_278C7C` | 100.0 | `MLB_VoiceKeyA_807EE2D0` | 91 |  |
| `0x807EE310` | `fn_1_278CBC` | 100.0 | `MLB_VoiceNameA_807EE310` | 97 |  |
| `0x807EE358` | `fn_1_278D04` | 100.0 | `MLB_VoiceCountA_807EE358` | 100 |  |

### `hle/mlb/collision_tree.cpp` (3)

MLB Power Pros 2008 (RL8E54) game-specific native: the stadium plane-tree walkers at 0x80C860E4 and 0x80C862EC (ovl_main fn_1_710A90 / fn_1_710C98: a volume against tree A or B) and 0x80C700A4 (fn_1_6FAA50: a segment, the ball's move, against tree B).  A stadium tbl has two trees of 0x1C-byte plane nodes (docs/ingenieria-inversa.md, «Árboles A y B»): A sorts the placements, B the collision triangles. Each side of a node is a child (u16 at +0x10 H / +0x12 L) or a leaf: a run of the tree's u16 list from a u16 start (+0x14 / +0x16), with a signed-byte count (+0x18 / +0x19). The walkers test the q...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80C700A4` | `fn_1_6FAA50` |  | `MLB_TreeWalkSegment_80C700A4` | 160 | (state, node index, segment start, segment end) |
| `0x80C860E4` | `fn_1_710A90` |  | `MLB_TreeWalk_80C860E4` | 141 | (state, node index, volume) |
| `0x80C862EC` | `fn_1_710C98` |  | `MLB_TreeWalkB_80C862EC` | 147 | (state, node index): the volume is in state +0x10 |

### `hle/mlb/game_camera.cpp` (2)

MLB Power Pros 2008 (RL8E54) game-specific natives: the match camera, for the stadium viewer's free camera and match views (docs/ingenieria-inversa.md, "Cámara del partido").  Camera objects (vtable 0x801568AC) keep eye (+0x40), target (+0x60) and up (+0x70) as (x, y, z, 1) in game units (decimetres, Y up, second base towards -Z), cot of half the projection's horizontal angle at +0x94 (CameraPose::fovY here holds that horizontal angle; the vertical one depends on the picture's aspect) and the view matrix at +0x154. - 0x80055D24 rebuilds the view every frame: LookAt (0x80055620) into +0x154, th...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80055D24` | `fn_80055D24` | 100.0 | `MLB_CameraUpdateView_80055D24` | 258 |  |
| `0x80C779D4` | `fn_1_702380` | 100.0 | `MLB_CameraDirector_80C779D4` | 272 |  |

### `hle/mlb/game_heaps.cpp` (1)

MLB Power Pros 2008 (RL8E54) game-specific native: the heap setup at 0x8005AF78.  The game makes two heaps at boot. The MEM1 one takes the whole MEM1 arena, but the MEM2 one gets a fixed 0x033E0000 - 0x800 bytes from the MEM2 arena start: exactly the retail MEM2 arena (0x90000800-0x933E0000), which the game fills completely on a Wii. The runtime gives MEM2 128 MB, yet that constant kept the game at ~52 MB, and a stadium graphics pack of ~31 MB no longer fit: the 32 MB allocation (0x8005A9DC, from 0x800434B8) returned NULL forever and the match hung at "Preparando partido".  This is the decompi...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8005AF78` | `fn_8005AF78` |  | `MLB_SetupHeaps_8005AF78` | 102 |  |

### `hle/mlb/gfx_options.cpp` (5)

optional lighter graphics (launcher VIDEO tab, Config.toml [video] shadows, crowd, fielding_fov, reflections). All off by default; each native below is then one predictable branch followed by the translation of the original function (kept callable by REGISTER_NATIVE_FUNCTION_AS), so the game runs exactly as before. docs/ingenieria-inversa.md section 20 has the reverse engineering.  - Player shadows, 0x806DA22C(character, mode): detaches the four shadow nodes (+0x14F0 blob, +0x1600 body, +0x17D0/+0x19A0 items), stores mode at +0x3A8 and attaches the ones the mode asks for: 1 = blob (one 4-trian...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8000DC70` | `fn_8000DC70` | 100.0 | `MLB_EnvMapPassCount_8000DC70` | 219 |  |
| `0x80054BEC` | `fn_80054BEC` | 100.0 | `MLB_CameraSetFov_80054BEC` | 210 |  |
| `0x806DA22C` | `fn_1_164BD8` |  | `MLB_CharShadowMode_806DA22C` | 171 |  |
| `0x806E4DBC` | `fn_1_16F768` | 100.0 | `MLB_BatSetVisible_806E4DBC` | 187 |  |
| `0x80C60A94` | `fn_1_6EB440` |  | `MLB_StadiumVisibility_80C60A94` | 198 |  |

### `hle/mlb/head_extra.cpp` (1)

Optional rigid attachment after an ordinary player's head (MLBPP_HEAD_EXTRA=1). RL8E54, reverse-engineering notes section 24. No change to the queued head or its shared model.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80015C10` | `fn_80015C10` |  | `MLB_HeadExtra_80015C10` | 306 | Draw the original once, then attach an independent rigid model to a visible player head. |

### `hle/mlb/life_calendar.cpp` (1)

MLB Life's calendar skips on any day slot. Research: local/analysis/life-calendar/salto.md. The Life calendar (scene 341, factory 0x809BAE04) is a subclass of Season's (0x80B53B08); its A on a date runs shared code (0x80B53FD0 month view, 0x80B54450 list view) that asks two Life hooks before the skip: vt+0x10C (0x809BAFA4) "may skip in this day slot" answers slot != 1, the slot being 2 bits at [[0x8104B5A8] + 0xF] (0 day, 1 night: the player only gets control back at night on a game day, so a game day could never be skipped), and vt+0x108 (0x809BAFD4) refuses on the September debut date. The n...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x809BAFA4` | `fn_1_445950` | 100.0 | `MLB_LifeCalendarSlot_809BAFA4` | 14 |  |

### `hle/mlb/mainmenu_port.cpp` (10)

PORT SETTINGS, a 13th button on the main menu (scene 5): A on it opens the game's OPTIONS screen (scene 0x12D) as PORT SETTINGS (options_port.h), the way the menu's B leaves for scene 0x1A1: scene->vfC0(scene, 0), state 7. OPTIONS goes back (0x1A1) to the menu, whose cursor returns to the button. Research: local/analysis/mainmenu-button/informe.md and local/analysis/port-settings/escena-informe.md. In short: - The screen (class vtable 0x80D4D8CC) builds its 12 buttons in 0x80644B44: five 0xF0 nodes per button (R +0x31D0, A +0x3D10, B +0x4850, C +0x5390, D +0x5ED0, + i * 0xF0) and four layer me...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x805EF2D8` | `fn_1_79C84` | 100.0 | `MLB_PressedUp_805EF2D8` | 794 | The pad's direction queries (0x805EEE30 with 0 up, 1 down, 2 right, 3 left), as the originals; masked while the menu's frame runs with our button chosen. A and B live in two_way.cpp. |
| `0x805EF2E0` | `fn_1_79C8C` | 100.0 | `MLB_PressedDown_805EF2E0` | 804 |  |
| `0x805EF2E8` | `fn_1_79C94` | 100.0 | `MLB_PressedRight_805EF2E8` | 814 |  |
| `0x805EF2F0` | `fn_1_79C9C` | 100.0 | `MLB_PressedLeft_805EF2F0` | 824 |  |
| `0x806437BC` | `fn_1_CE168` |  | `MLB_MainMenuDestroy_806437BC` | 782 | 0x806437BC (screen, free): the destructor. Ours goes first, while the screen's nodes are alive: the sparkle back on a button of the game's (it deletes it), then our meshes, nodes and block. |
| `0x80643DAC` | `fn_1_CE758` | 89.8 | `MLB_MainMenuFrame_80643DAC` | 725 | 0x80643DAC (screen): the menu's frame (cursor, A, B, label turns, selected look, pulse). |
| `0x80644B44` | `fn_1_CF4F0` | 94.3 | `MLB_MainMenuBuild_80644B44` | 705 | 0x80644B44 (screen): builds the buttons, help box and sparkle. Rows moved first; then the buttons made smaller, the label painted, and our button. |
| `0x80645EE0` | `fn_1_D088C` |  | `MLB_MainMenuSelected_80645EE0` | 742 | 0x80645EE0 (screen): the selected look of every button, each frame. With our button chosen the cursor's index is 12, and the glow check reads and may set byte +0x2BA0 + 12, the first byte of float +0x2BAC: kept. |
| `0x80646690` | `fn_1_D103C` | 100.0 | `MLB_MainMenuFadeIn_80646690` | 753 | 0x80646690 (screen): fade in, alpha +0x2BDC on every button's R. |
| `0x80646718` | `fn_1_D10C4` | 100.0 | `MLB_MainMenuFadeOut_80646718` | 766 | 0x80646718 (screen): fade out; at the end each R is hidden. |

### `hle/mlb/minor_league_ui.cpp` (14)

AA and A in the game's roster screen (docs/roadmap/aa-a.md, phase 3; reverse engineering: local/analysis/player-table/ui-aa-a.md, decomp of the screen in text_00540674.c). Scene 264 (Commands, 1st item: "MLB/AAA SWITCH INFO") shows two levels side by side; L and R turn the pair: MLB \| AAA (the game's own), AAA \| AA, AA \| A. A player moves one level at a time with the screen's own swap. - The AA/A rows are the store's players of the screen's team under fake ids (AA 0xE001.., A 0xE101..), outside every range the game gives a table (ids >= 12001 resolve to nothing). Their 0xB0 records are copied ...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80628794` | `fn_1_B3140` | 100.0 | `MLB_SideB_80628794` | 600 |  |
| `0x806287C4` | `fn_1_B3170` | 100.0 | `MLB_SideC_806287C4` | 601 |  |
| `0x808621F4` | `fn_1_2ECBA0` | 100.0 | `MLB_PlayerRecord_808621F4` | 589 | 0x808621F4 (id): id -> record; the AA/A rows' fake ids give their copies in the arena. |
| `0x80ABD8A8` | `fn_1_548254` | 100.0 | `MLB_RosterScreenDestroy_80ABD8A8` | 597 | 0x80ABD8A8 (scene, flags): scene 264's destructor; the shared header pills go back to the game's own. |
| `0x80ABDB08` | `fn_1_5484B4` | 100.0 | `MLB_RosterScreenLoad_80ABDB08` | 592 | 0x80ABDB08 (scene): the screen's load; every screen opens on the game's pair. The same class is the registration list (scenes 295, 306: mode +0x2D48 = 1, set by the factory): only the two-column screen (mode 0) takes the minors. |
| `0x80ABDB58` | `fn_1_548504` | 100.0 | `MLB_RosterHelpBar_80ABDB58` | 598 | 0x80ABDB58 (scene): the screen's help bar (vt+0xE4, fn_1_548504: the game's list 13, A Advance, B Back, C Player ABL, START Help), compiled later by vt+0x60. The two-column screen gets "L R Level Change" after it, the way the game's own screens show a pair (fn_1_75716C): L with no label (0x8065A6A0: screen, button 4, 0), then R with the label (0x8065A6B4: screen, button 5, pack 0x29, "Level Change" 0x40000C20), while the bar (+0x2930) is not compiled yet (byte +0x4E4 = 0). Research: local/analysis/roster-screen/help-bar.md. |
| `0x80ABDD7C` | `fn_1_548728` | 100.0 | `MLB_RosterScreenInput_80ABDD7C` | 594 | 0x80ABDD7C (scene): the screen's navigation state. R / L (0x805EF564 / 0x805EF5F4, as the OPTIONS tabs read them) turn the pair: both columns are filled again (vt+0x104: column 0 into +0x2D50, column 1 into +0x2D70 and its copy +0x2D90) and redrawn (0x80ABF7DC, fn_1_54A188). On our pairs the MLB rules of the column (1 pitcher, 9 fielders, 25 players) do not apply: their lock on OK (+0x2CEC) is lifted before the game reads it. |
| `0x80ABF4CC` | `fn_1_549E78` | 100.0 | `MLB_RosterColumnFill_80ABF4CC` | 593 | 0x80ABF4CC (scene, column, list, ids): a column's rows. On our pairs each column holds its level through the game's row adder 0x80ABF5BC (list, &payload): {u16 id, s32 state, u8 0, u8 0, u8 origin}: the team's AAA players (the game's roster ids after its MLB ones, +0x2CEE from +0x2CD0, state as the game's fill reads it, 0x80AF3354), or the store's AA / A players as fake ids (state 9: none). Capacity: AAA up to the 44 slots, AA and A 30 each. |
| `0x80ABF64C` | `fn_1_549FF8` | 100.0 | `MLB_RosterConfirm_80ABF64C` | 595 | 0x80ABF64C (scene, list0, list1): the screen's confirm (vt+0x108). The game moves its own MLB/AAA rows (origins 0 and 1); ours it leaves alone, and are moved here after it. AAA \| AA: AAA players put in the AA column go down (Export), AA players put in the AAA column come up (Import: a new id, at AAA). AA \| A: a level change in the store. Down first, so a one-for-one swap fits in the 44. |
| `0x80ABF7DC` | `fn_1_54A188` | 99.7 | `MLB_RosterColumnRedraw_80ABF7DC` | 602 | 0x80ABF7DC (scene, column): a column's redraw. |
| `0x80AEC918` | `fn_1_5772C4` | 100.0 | `MLB_PlayerCard_80AEC918` | 596 | 0x80AEC918 (scene, id): the player card (fn_1_5772C4, text_00575228.c). An AA/A row has no team slot for the game's lookup (mode vt+0x24 team, 0x805F5518 index, 0x805F5554 slot), so the card gets the row's own copies: record, slot, and the flag from table A (0x80B9FD60) as the game computes it. The rest is the game's. |
| `0x80AFA708` | `fn_1_5850B4` | 100.0 | `MLB_PlayerStyle_80AFA708` | 590 | 0x80AFA708 / 0x80B0724C (id): the mode's own maps by id; nothing for a fake id. |
| `0x80B0724C` | `fn_1_591BF8` | 100.0 | `MLB_PlayerSlotById_80B0724C` | 591 |  |
| `0x80B3790C` | `fn_1_5C22B8` | 100.0 | `MLB_SideA_80B3790C` | 599 | 0x80B3790C / 0x80628794 / 0x806287C4 (id): side tables A, B, C by id (no upper bound in the game); a fake id reads its row's copies in the arena. |

### `hle/mlb/modern_postseason.cpp` (25)

Original bodies preserve legacy saves and the game's non-postseason side effects.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80B4BB28` | `fn_1_5D64D4` | 100.0 | `MLB_PostseasonCalendar_80B4BB28` | 572 |  |
| `0x80B739AC` | `fn_1_5FE358` | 100.0 | `MLB_PostseasonResult_80B739AC` | 612 |  |
| `0x80B88264` | `fn_1_612C10` | 100.0 | `MLB_PostseasonSeries_80B88264` | 579 |  |
| `0x80B882B0` | `fn_1_612C5C` | 100.0 | `MLB_PostseasonCurrentSeries_80B882B0` | 586 |  |
| `0x80B88458` | `fn_1_612E04` | 100.0 | `MLB_PostseasonMember_80B88458` | 596 |  |
| `0x80B88880` | `fn_1_61322C` | 100.0 | `MLB_PostseasonRound_80B88880` | 737 | MLB DATA's postseason title (0x80B52240, a table by the stored round [P + 640]; 3, POSTSEASON, once the World Series is over) reads round 0 during the Wild Card round, DIVISIONAL SERIES: it gets 3. Only that caller: the bracket itself (0x80B8A280) skips filling its slots on round 3. |
| `0x80B897F0` | `fn_1_61419C` | 100.0 | `MLB_PostseasonBracketTiles_80B897F0` | 727 |  |
| `0x80B899B8` | `fn_1_614364` | 100.0 | `MLB_PostseasonBracketSlots_80B899B8` | 722 |  |
| `0x80B89FE0` | `fn_1_61498C` | 100.0 | `MLB_PostseasonDestroy_80B89FE0` | 685 |  |
| `0x80B8A054` | `fn_1_614A00` |  | `MLB_PostseasonClose_80B8A054` | 681 |  |
| `0x80B8A250` | `fn_1_614BFC` |  | `MLB_PostseasonOpen_80B8A250` | 677 |  |
| `0x80B8AC38` | `fn_1_6155E4` | 100.0 | `MLB_PostseasonBracketGames_80B8AC38` | 695 | After a game the bracket animates that day's games as series first[round] + slot. On Wild Card days the stored round is 0, so a Wild Card game would be drawn as a Division Series whose teams are not on the eight-team bracket (0x80B898FC returns -1 and 0x80B89A84 calls through a garbage object): skip it. |
| `0x80B8AD28` | `fn_1_6156D4` |  | `MLB_PostseasonBracketGame_80B8AD28` | 703 | Same mapping for each game the bracket screen simulates (0x80B8AF30): no Division Series to update yet. |
| `0x80B8D69C` | `fn_1_618048` | 100.0 | `MLB_PostseasonClinched_80B8D69C` | 763 |  |
| `0x80B8D6F4` | `fn_1_6180A0` | 100.0 | `MLB_PostseasonWildCard_80B8D6F4` | 773 |  |
| `0x80B8E8B4` | `fn_1_619260` |  | `MLB_PostseasonQualify_80B8E8B4` | 600 |  |
| `0x80B8ED34` | `fn_1_6196E0` |  | `MLB_PostseasonChampionship_80B8ED34` | 637 |  |
| `0x80B8EF78` | `fn_1_619924` |  | `MLB_PostseasonWorld_80B8EF78` | 652 |  |
| `0x80B8F5FC` | `fn_1_619FA8` |  | `MLB_PostseasonDaily_80B8F5FC` | 617 |  |
| `0x80B8F97C` | `fn_1_61A328` | 100.0 | `MLB_PostseasonPrepare_80B8F97C` | 605 |  |
| `0x80B9841C` | `fn_1_622DC8` | 100.0 | `MLB_PostseasonDivisionSchedule_80B9841C` | 621 |  |
| `0x80B9849C` | `fn_1_622E48` | 100.0 | `MLB_PostseasonChampionshipSchedule_80B9849C` | 625 |  |
| `0x80B9853C` | `fn_1_622EE8` | 100.0 | `MLB_PostseasonWorldSchedule_80B9853C` | 629 |  |
| `0x80B9B5F8` | `fn_1_625FA4` | 100.0 | `MLB_CalendarLabel_80B9B5F8` | 923 |  |
| `0x80B9C4C0` | `fn_1_626E6C` | 99.5 | `MLB_CalendarMonth_80B9C4C0` | 960 |  |

### `hle/mlb/new_stadiums.cpp` (2)

MLB Power Pros 2008 (RL8E54) game-specific natives: stadiums added by mods (mods::NewStadiums).  The game knows 40 stadiums. GetStadiumFiles (0x80C7AF48) reads their files from a 40-entry table. The Exhibition stadium select screen builds a carousel of stadium numbers at +0x296C (count +0x2968, cursor +0x2938, room for 38: 30 MLB + the unlocked originals) and shows the entry under the cursor with ShowStadium (0x80CD3F6C) after every move.  New stadiums are extra carousel entries after the game's. The list has 1 to 8 free slots, so they scroll through them as a window: ShowStadium sees the curs...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80C7AF48` | `fn_1_7058F4` | 100.0 | `MLB_GetStadiumFiles_80C7AF48` | 222 | GetStadiumFiles(out, number) (0x80C7AF48): out = table[number - 1] (gfx id, tbl id, tbl root). |
| `0x80CD3F6C` | `fn_1_75E918` | 100.0 | `MLB_ShowStadium_80CD3F6C` | 196 | ShowStadium(screen, number, force) (0x80CD3F6C) of the Exhibition stadium select. The game's version: when the resource manager is idle it loads the stadium's menu pack once (flag at +0x2941 + number), and once loaded draws it on both display objects (modes 1 and 2) unless it is already the one shown (+0x293C). Same here, plus the new stadiums. |

### `hle/mlb/options_row.cpp` (17)

Season Settings rows of our own in SYSTEM > OPTIONS (scene 0x12D): CONTRACTS (always; season_contracts.cpp: Original 5 years / 30 M$, The Show 15 / 35 M$, Modern 15 / 65 M$), and for long games (season_retire.h) RETIRE AGE (35..50), RETIRE LIMIT (season_retire.h kRetireLimits) and DRAFT ROUNDS (1..10, season_draft.cpp). The Season tab holds 18 rows: 14 of the game's, then these four (CONTRACTS first, so it can show alone). docs/ingenieria-inversa.md "Opciones de la temporada" has the screen; in short: - 0x80BC57B0 fills a tab: Season shows {18, 17, 14}[2] rows (0x80D2ADA8); row i gets lbl_1_ro...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x809C4940` | `fn_1_44F2EC` |  | `MLB_LifeSystemRead_809C4940` | 894 | 0x809C4940 (screen): reads the settings (entry, and B reverting): ours too. |
| `0x809C4B74` | `fn_1_44F520` |  | `MLB_LifeSystemChanged_809C4B74` | 905 | 0x809C4B74 (screen): are there changes (lights OK; B reverts)? Ours counts. |
| `0x809C4EBC` | `fn_1_44F868` |  | `MLB_LifeSystemApply_809C4EBC` | 914 | 0x809C4EBC (screen): applies the settings (OK, SAVE): ours is written to [life]. |
| `0x809C5670` | `fn_1_45001C` | 100.0 | `MLB_LifeSystemBuild_809C5670` | 886 | 0x809C5670 (screen): builds the SYSTEM screen; then our row's four widgets. |
| `0x809C7C84` | `fn_1_452630` |  | `MLB_LifeSystemButtons_809C7C84` | 1001 | 0x809C7C84 (screen): the buttons' input; up into the right column now lands on our row (its new bottom). |
| `0x809C81B0` | `fn_1_452B5C` |  | `MLB_LifeSystemRows14_809C81B0` | 990 |  |
| `0x809C87C8` | `fn_1_453174` |  | `MLB_LifeSystemRows10_809C87C8` | 982 |  |
| `0x809C9154` | `fn_1_453B00` |  | `MLB_LifeSystemValues_809C9154` | 924 | 0x809C9154 (screen): shows each row's value, every frame: ours shows its current one. |
| `0x80BC4E3C` | `fn_1_64F7E8` |  | `MLB_OptionsInput_80BC4E3C` | 603 | 0x80BC4E3C (screen): the screen's input each frame (state 0 of 0x80BC4CE4: L / R tabs, A on a row, OK, CANCEL, B on the buttons). PORT SETTINGS turns the screen into CONTROLS and back here, out of the game's A. |
| `0x80BC5110` | `fn_1_64FABC` | 100.0 | `MLB_OptionsRowA_80BC5110` | 593 | 0x80BC5110 (screen): A on a row takes its next value (and, on the Season and Controller tabs, changes the rows that depend on it). PORT SETTINGS has rows of its own: options_port.cpp. |
| `0x80BC57B0` | `fn_1_65015C` | 97.1 | `MLB_OptionsFillTab_80BC57B0` | 537 | 0x80BC57B0: fills the current tab. PORT SETTINGS fills its own; otherwise the game's tables come back first. |
| `0x80BC5A6C` | `fn_1_650418` | 100.0 | `MLB_OptionsHelp_80BC5A6C` | 585 | 0x80BC5A6C (screen, cursor message): the help line; our rows have none of their own, so the screen's. |
| `0x80BC69CC` | `fn_1_651378` | 53.6 | `MLB_OptionsKeep_80BC69CC` | 554 | 0x80BC69CC: the shown values become the entry copy; our rows start at the configured values. Each screen calls it once while it is built: PORT SETTINGS decides there whether this screen is its own. |
| `0x80BC6B84` | `fn_1_651530` | 100.0 | `MLB_OptionsApply_80BC6B84` | 567 | 0x80BC6B84: OK applies the values; then ours are saved. PORT SETTINGS saves its own instead. |
| `0x80C14F94` | `fn_1_69F940` | 93.3 | `MLB_OptionsRowNext_80C14F94` | 652 | 0x80C14F94 (row): A takes the next value; says whether it changed. |
| `0x80C15228` | `fn_1_69FBD4` | 100.0 | `MLB_OptionsRowCount_80C15228` | 614 | 0x80C15228 (row): how many values its set has. |
| `0x80C15240` | `fn_1_69FBEC` | 82.5 | `MLB_OptionsRowValue_80C15240` | 633 | 0x80C15240 (row): draws its value (picture, then the value's color and place). Ours: the game's own draw with sets[N] pointing at our table for the call (those slots are the first words of the counts table). |

### `hle/mlb/pitcher_delivery.cpp` (3)

the Action Replay presets "Pitch from the Stretch Only" and "Faster Pitcher Delivery" on PC.  The pitcher's motion controller is at pitcher + 0x77D8 ([+4] the body, [+0x10] the player, whose [+0x10] is the pitching form). Its byte +0x28 says whether he works from the set position: with it, the delivery handlers play the pack's set motions (slot 0x1B and up of the form's 1MPP pack) instead of the windup ones (slot 0), and 0x806F3358 reads the release frame from the set column of the form table (0x80D75A3C + form * 0x1C, +8 instead of +4). The pitcher code sets it through 0x806AF180 from 0x80CB3...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x806AF180` | `fn_1_139B2C` | 100.0 | `MLB_PitcherSetPosition_806AF180` | 124 | 0x806AF180: stb r4, 0x28(r3). The set position flag of the pitcher's motion controller. |
| `0x806AF198` | `fn_1_139B44` | 100.0 | `MLB_PitcherDeliveryRate_806AF198` | 142 | 0x806AF198: stfs f1, 0x24(r3). The rate of the motion that leads to the release. |
| `0x806E78E0` | `fn_1_17228C` |  | `MLB_MotionAdvance_806E78E0` | 154 | 0x806E78E0 (body, loop, layer, which, f1 rate): advances a motion. Only the pitcher's first motion (return 0x806B0444) and follow-through (return 0x806B0FC8) change. |

### `hle/mlb/player_password.cpp` (2)

Player passwords through the clipboard or a file (player_password.h): Ctrl+V (or the Paste / Import buttons) on My Data > Password Input puts a password into the screen, as if typed; then OK takes it as usual. Ctrl+C (or Copy / Export) on Password Display gives the shown one.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80677CB8` | `fn_1_102664` | 100.0 | `MLB_PasswordGridText_80677CB8` | 573 | 0x80677CB8 (grid text, player): as the original, `obj + 0x548` and 0x8058CCD0. Its only caller, 0x8067A764, makes a player's password for a Password Display grid: it copies the player there, then 0x80677D88 / 0x80677F50 encode it into `obj` (u16 codes from the tables at 0x80D52998, the colour in the high bits dropped; 0xFFFF after the last). The grid is kept so Ctrl+C reads the finished text. |
| `0x8083F9E4` | `fn_1_2CA390` | 100.0 | `MLB_PasswordInputUpdate_8083F9E4` | 545 | 0x8083F9E4 (Password Input screen): its update, as the original (the state at +0x2938 picks the step); while typing (state 1) it first takes a pasted password. |

### `hle/mlb/rel_loader.cpp` (1)

MLB Power Pros 2008 (RL8E54) game-specific native: the overlay loader at 0x80051474.  The translated ovl_main.rel code has its module and BSS addresses baked in (config/wiicompiled/rl8e54.yml: load_address 0x80575580, bss_address 0x8102B0C0), but the game allocates both from its main heap, so where they land depends on the heap state at that moment. On the console (and in Dolphin) the REL block takes a whole 0xAB5B20-byte free block and the BSS follows at 0x8102B0C0; the runtime's different thread interleaving left a split block there, put the BSS 0x20 lower, and the BSS tail then overwrote th...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80051474` | `fn_80051474` |  | `MLB_LoadOverlay_80051474` | 147 |  |

### `hle/mlb/sc_aspect_ratio.cpp` (1)

SCGetAspectRatio (0x800D3374).  The game draws in 16:9 when the Wii settings say the TV is widescreen: it asks SCGetAspectRatio from five places (0x8004D994, 0x80055928, 0x80062D24 and, in the REL, 0x807AB5D4 and 0x80CCAE3C). The original reads "IPL.AR" from SYSCONF, which a fresh install does not have, so it returned 0 (4:3) and "Force 16:9" only stretched a 4:3 image. Wiicompiled's own SC hook carries Mario Kart Wii's address and stays unbound here; this native answers from the launcher's video settings instead.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800D3374` | `fn_800D3374` | 100.0 | `MLB_SCGetAspectRatio_800D3374` | 25 |  |

### `hle/mlb/sc_check_status.cpp` (1)

SCCheckStatus (0x800D1AB0), decompiled.  OSInit spins on `while (SCCheckStatus() == SC_STATUS_BUSY)` while SCInit's asynchronous SYSCONF read runs. On the console the IPC interrupt delivers the read's callbacks during that spin; the runtime queues IOS callbacks and only drains them from the scheduler and alarm paths, which a spin never reaches. This native drains the queue first (the interrupt), then runs the original body.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800D1AB0` | `fn_800D1AB0` |  | `MLB_SCCheckStatus_800D1AB0` | 68 |  |

### `hle/mlb/season_cap.cpp` (32)

Season mode past 10 seasons: the cap, years 10..19 of the 10-year tables, and the moving window with no limit (season_cap.h).

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8082B544` | `fn_1_2B5EF0` | 100.0 | `MLB_PlayerBirthYear_8082B544` | 436 | 0x8082B544 (player): its birth year, 11 bits at bit 1 of +0x80. |
| `0x8082D6D0` | `fn_1_2B807C` | 100.0 | `MLB_SetPlayerBirthYear_8082D6D0` | 449 | 0x8082D6D0 (player, year): sets the birth year, kept within 1900..2047. |
| `0x80AF15EC` | `fn_1_57BF98` | 100.0 | `MLB_SpinnerSet_80AF15EC` | 496 | 0x80AF15EC (spinner, value): sets a spinner's value within its range and shows it. As the original; MLB Career's year spinner shows "20" and two digits from 2000 on. |
| `0x80B4A888` | `fn_1_5D5234` | 100.0 | `MLB_SeasonYear_80B4A888` | 539 | 0x80B4A888: the season's year, 2008 + index (+ the seasons that left the window). |
| `0x80B74BB4` | `fn_1_5FF560` | 100.0 | `MLB_SeasonNext_80B74BB4` | 650 | 0x80B74BB4: the next season (index + 1, from the 1/1 rollover 0x80B4E564). With no limit, season 20 moves the window instead, so the index stays 19. |
| `0x80B74C00` | `fn_1_5FF5AC` | 100.0 | `MLB_SeasonShortYear_80B74C00` | 546 | 0x80B74C00: the calendar's 2-digit year, index + 8 (+ the offset). A leaf the translator inlined in 32 functions; this registration keeps it a call. |
| `0x80B9D450` | `fn_1_627DFC` | 100.0 | `MLB_CalendarTitle_80B9D450` | 634 |  |
| `0x80BECF40` | `fn_1_6778EC` | 100.0 | `MLB_AnnualResultsFill_80BECF40` | 832 | 0x80BECF40 (screen): fills the pages of the past years, puts the cursor on this year. |
| `0x80BECFD0` | `fn_1_67797C` | 100.0 | `MLB_AnnualResultsPage_80BECFD0` | 852 | 0x80BECFD0 (screen): the cursor moved; highlight the new page and show its year. |
| `0x80C06534` | `fn_1_690EE0` | 100.0 | `MLB_SeasonCount_80C06534` | 525 | 0x80C06534: number of seasons (returns 10 in the original), a virtual of Season mode's scenario; 0x80C0C50C keeps it in [0x8104BA2C] (through 0x80BA0878). |
| `0x80C0D438` | `fn_1_697DE4` | 100.0 | `MLB_SeasonFinished_80C0D438` | 533 | 0x80C0D438: has Season mode ended (bit 0x20 of [state + 0x104])? Not for an ending that came before this game's last season. |
| `0x80C0D614` | `fn_1_697FC0` | 100.0 | `MLB_FinanceAnnual_80C0D614` | 680 | 0x80C0D614 (year, item): yearly summary. |
| `0x80C0D658` | `fn_1_698004` | 100.0 | `MLB_FinanceClose_80C0D658` | 694 | 0x80C0D658: the balance closes this month's and this year's row. |
| `0x80C0D6D0` | `fn_1_69807C` | 100.0 | `MLB_FinanceExpense_80C0D6D0` | 715 |  |
| `0x80C0D758` | `fn_1_698104` | 100.0 | `MLB_FinanceIncome_80C0D758` | 717 |  |
| `0x80C0D818` | `fn_1_6981C4` | 100.0 | `MLB_FinanceYearlySet_80C0D818` | 730 | 0x80C0D818 (year, value) / 0x80C0D85C (year): the yearly value. |
| `0x80C0D85C` | `fn_1_698208` | 100.0 | `MLB_FinanceYearlyGet_80C0D85C` | 740 |  |
| `0x80C10424` | `fn_1_69ADD0` | 100.0 | `MLB_YearPicture_80C10424` | 869 | 0x80C10424 (list, year): the year's title picture, from the game's 10 (0x80E98850: 2008..2017). Other years get none rather than a wrong one. |
| `0x80C417A8` | `fn_1_6CC154` | 100.0 | `MLB_RecordWrite_80C417A8` | 760 | 0x80C417A8 (year, k, source): writes team record k of a year (16 bytes; 0x80C342B4 at the index). |
| `0x80C41800` | `fn_1_6CC1AC` | 100.0 | `MLB_Record_80C41800` | 776 |  |
| `0x80C41830` | `fn_1_6CC1DC` | 100.0 | `MLB_Record_80C41830` | 778 |  |
| `0x80C41860` | `fn_1_6CC20C` | 100.0 | `MLB_Record_80C41860` | 780 |  |
| `0x80C4189C` | `fn_1_6CC248` | 100.0 | `MLB_Record_80C4189C` | 782 |  |
| `0x80C418F4` | `fn_1_6CC2A0` | 100.0 | `MLB_Record_80C418F4` | 784 |  |
| `0x80C4194C` | `fn_1_6CC2F8` | 100.0 | `MLB_Record_80C4194C` | 786 |  |
| `0x80C419A4` | `fn_1_6CC350` | 100.0 | `MLB_Record_80C419A4` | 788 |  |
| `0x80C419FC` | `fn_1_6CC3A8` | 100.0 | `MLB_Record_80C419FC` | 790 |  |
| `0x80C41A54` | `fn_1_6CC400` | 100.0 | `MLB_Record_80C41A54` | 792 |  |
| `0x80C41AAC` | `fn_1_6CC458` | 100.0 | `MLB_Record_80C41AAC` | 794 |  |
| `0x80C41B04` | `fn_1_6CC4B0` | 100.0 | `MLB_Record_80C41B04` | 796 |  |
| `0x80C41B5C` | `fn_1_6CC508` | 100.0 | `MLB_Record_80C41B5C` | 798 |  |
| `0x80C4762C` | `fn_1_6D1FD8` | 100.0 | `MLB_LuxuryThreshold_80C4762C` | 671 | 0x80C4762C (year): the luxury tax threshold, from the game's table of 10 (0x80D2F9B8). Called with 0x80B4A7DC's season for today by the tax (0x80C4764C) and the screens that show it. Past 2017 the original reads the next table (no tax, then tax on the whole payroll from 2021); with more seasons the threshold goes on by the table's last step, counting the seasons that left the window. |

### `hle/mlb/season_contracts.cpp` (7)

longer and bigger contracts ([season] contract_years 5..15, contract_salary 30000..65000 thousands of $; the in-game Season option "Contracts", options_row.cpp). Research: local/analysis/contracts/contratos.md; docs/ingenieria-inversa.md "Contratos". - The save already holds them: salary is a u16 of thousands of $ in table A (+0x02 now, +0x04 asked, up to 65,535), years left are 7 bits of table A word +0x0C; the stock roster already carries 6-10 year deals. - What limits them are constants: the offer dialog (renewal and free agents, 0x80C39D00) offers 1..5 years and 390..30,000, its years fiel...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8097695C` | `fn_1_401308` | 99.2 | `MLB_LifeRenewalOffer_8097695C` | 216 |  |
| `0x809769F0` | `fn_1_40139C` | 99.3 | `MLB_LifeFreeAgentOffer_809769F0` | 306 |  |
| `0x809CDDA8` | `fn_1_458754` | 100.0 | `MLB_LifeOfferScreenFree_809CDDA8` | 275 |  |
| `0x809CDE60` | `fn_1_45880C` |  | `MLB_LifeOfferScreen_809CDE60` | 255 |  |
| `0x80A17978` | `fn_1_4A2324` | 100.0 | `MLB_LifeCareerEarnings_80A17978` | 286 | 0x80A17978 fn_1_4A2324 (salary): adds a season's salary to the Life player's career earnings (+0x58, capped at 9,999,999 x 100 $). Its only caller, the new season (0x80A1AFAC), passes the salary cut to 16 bits, so any salary over 6.5 M$ added a wrong amount (also in the game, with its 30 M$ top): the full salary (+0x44) is added. |
| `0x80B3CEBC` | `fn_1_5C7868` | 100.0 | `MLB_RenewalSalary_80B3CEBC` | 174 | 0x80B3CEBC fn_1_5C7868 (id, salary, &newSalary, &percent): a renewal's new salary from its raise percent (text_005C6D04.c, 100%): service boosts and band scale (0x80B3CB30), percent rounding (0x80B3CC98), the pre-arbitration ceiling (0x80B3CDEC) and rounding to 10 (0x80B3CCD4) on a local, then the clamp to 390..cap, giving back the percent the clamped salary means. The cap is Salary() (30,000 in the game). |
| `0x80C3A4D4` | `fn_1_6C4E80` | 91.1 | `MLB_OfferFields_80C3A4D4` | 137 |  |

### `hle/mlb/season_draft.cpp` (11)

The June draft in long games (season_retire.h LongGameActive): 1 to 10 rounds ([season] draft_rounds) and at least 100 prospects (rounds x teams + 10), instead of the game's 2 rounds of 70. docs/ingenieria-inversa.md "Draft" has the game's side; in short: - The draft manager ([season object + 0x35FC], made by 0x80B56718 with 0x2CC bytes) holds 70 entries of 8 bytes from +0xC (id u16, team s32; 0x20 = none), the board u16 [2][32] at +0x23C, round +0x2BC, pick +0x2C0, the user's picks u16 [2] at +0x2C4 and their count +0x2C8. Its methods: 0x80B5732C init, 0x80B56748 makes the class (writes the e...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80B56718` | `fn_1_5E10C4` | 100.0 | `MLB_DraftNew_80B56718` | 459 | 0x80B56718: makes the draft manager. Ours is larger (our part after the game's 0x2CC bytes). |
| `0x80B56748` | `fn_1_5E10F4` | 97.6 | `MLB_DraftClass_80B56748` | 537 | 0x80B56748 (manager, season index): makes the class. Ours: rounds x teams + 10 prospects, at least 100, in chunks of at most 70 copied into our entries; fewer when the player table is nearly full, and then only the rounds the class can fill are played. |
| `0x80B57140` | `fn_1_5E1AEC` | 100.0 | `MLB_DraftEntry_80B57140` | 549 | 0x80B57140 (manager, index): an entry. Ours: through the view. |
| `0x80B57150` | `fn_1_5E1AFC` | 100.0 | `MLB_DraftBoard_80B57150` | 563 | 0x80B57150 (manager, index): the board. The screen reads 0..31 for its first round and 32.. for its last; ours shows the round being played. |
| `0x80B57160` | `fn_1_5E1B0C` | 100.0 | `MLB_DraftPick_80B57160` | 605 | 0x80B57160 (manager, id, team): a pick (contract, entry, board, the user's list). The game's code runs with the round and the user's count it can hold (its board and list are 2 long); ours records the real ones. |
| `0x80B57318` | `fn_1_5E1CC4` | 100.0 | `MLB_DraftRound_80B57318` | 622 | 0x80B57318 (manager): the round, as the screen asks it: 0 first, 1 second (the original's last), 2 over. The screen also takes it as its board page (0 or 1), so ours says 1 from the 2nd round on; while the screen builds its prospect list, where 0 means "with each one's details", ours says 0 until the last round. |
| `0x80B5732C` | `fn_1_5E1CD8` | 100.0 | `MLB_DraftInit_80B5732C` | 475 | 0x80B5732C: resets the manager; ours too (no entries, empty board, the view in order). |
| `0x80B574FC` | `fn_1_5E1EA8` | 100.0 | `MLB_DraftDone_80B574FC` | 687 | 0x80B574FC (manager): is the draft over (every team picked in the last round)? |
| `0x80B57554` | `fn_1_5E1F00` | 100.0 | `MLB_DraftUserPick_80B57554` | 698 | 0x80B57554 (manager, k): the user's k-th pick. |
| `0x80B9603C` | `fn_1_6209E8` | 100.0 | `MLB_MoveLevel_80B9603C` | 204 |  |
| `0x80BBB9A8` | `fn_1_646354` |  | `MLB_DraftList_80BBB9A8` | 712 | 0x80BBB9A8 (screen): builds the draft screen's prospect list (70 rows, with each one's details only while the screen's round is 0). Ours first puts the prospects still available at the top of the view; in the last round the view stays as the details were built. |

### `hle/mlb/season_growth.cpp` (2)

in-season growth of CPU players, fixed, and the same growth for AA and A. docs/ingenieria-inversa.md "Crecimiento de jugadores y estrellas del draft"; decomp: text_005ED614.c (fn_1_5FB3F0, fn_1_5FB9B8, fn_1_5FB698, fn_1_5FBDA8; worklogs in local/analysis/draft-stars/). - The game (fn_1_5FB384, phases 4-9) scores every CPU team's player (fn_1_5FB3F0: stars + 2 for a record flag + an age weight, then random(score + 1)) and raises one ability of its top 3 (flag 0), 4 or 5 (flag 1) through fn_1_5FB9B8. That function has three bugs: its pickers divide an ability by its cap in integers, so flag 1 (m...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80B709D8` | `fn_1_5FB384` | 100.0 | `MLB_CpuGrowthPass_80B709D8` | 191 | 0x80B709D8 fn_1_5FB384 (self): the CPU teams' growth pass, then AA and A. The game's own gate (fn_1_5FB3F0: self->vf0C() and fn_1_5D6E0C(fn_1_62B6B0())) holds for the minors too. |
| `0x80B7100C` | `fn_1_5FB9B8` | 100.0 | `MLB_CpuGrowOne_80B7100C` | 189 | 0x80B7100C fn_1_5FB9B8 (self, entry, flag): one CPU player's raise (entry +0: his record), fixed. |

### `hle/mlb/season_header.cpp` (6)

the Season office header (scene 212) also counts AA and A. Research: local/analysis/season-header/hallazgos.md (task B). - The header (0x80C0693C, 0x150 bytes) shows "MLB n" and "AAA n": two number widgets (+0x10C, +0x110) set through 0x80C076E0 / 0x80C076F4 (hdr, n), and the labels are pictures of pack 0x7A's 512 x 256 C8 atlas (si_member_mlb uv (312,99), si_member_aaa uv (360,99), 48 x 20). There is no room for two more lines. - So L (which the office menu does not read) turns the header between MLB/AAA and AA/A, and the menu's help bar says so ("L Change"): the numbers through the game's ow...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80AF20E0` | `fn_1_57CA8C` | 100.0 | `MLB_SeasonText_80AF20E0` | 373 | 0x80AF20E0 fn_1_57CA8C (group, id): a Season text; 0x15:7 (only the office menu asks group 0x15) is ours. |
| `0x80BCBDAC` | `fn_1_656758` | 100.0 | `MLB_OfficeHelpBar_80BCBDAC` | 260 |  |
| `0x80BCCE74` | `fn_1_657820` | 100.0 | `MLB_OfficeMenuFrame_80BCCE74` | 378 | 0x80BCCE74 fn_1_657820 (menu): the office menu's per-frame browsing; L (0x805EF5F4, as the OPTIONS tabs read it) turns the header this menu holds (menu + 0x2BD0), with the game's cursor sound. |
| `0x80C04054` | `fn_1_68EA00` | 100.0 | `MLB_HelpTitle_80C04054` | 375 | 0x80C04054 / 0x80C04078 (topic, page): a help page's title and body. The window reads the title once, so the topic's title (all its pages) names the four levels. |
| `0x80C04078` | `fn_1_68EA24` | 100.0 | `MLB_HelpBody_80C04078` | 376 |  |
| `0x80C07A38` | `fn_1_6923E4` | 100.0 | `MLB_OfficeHeaderFill_80C07A38` | 377 | 0x80C07A38 fn_1_6923E4 (hdr): fills the header (team, date, points, salary, MLB/AAA counts); it starts on the MLB/AAA page with the game's labels, and the AA/A counts are taken for its turn. |

### `hle/mlb/season_retire.cpp` (1)

Retirements in long Season mode games and MLB Life careers (season_retire.h).

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80B97624` | `fn_1_621FD0` | 99.9 | `MLB_RetireSelect_80B97624` | 196 | 0x80B97624(object, kind): end of season, who retires (season_retire.h). The original in 10-season games and with RETIRE LIMIT "original"; past 10 seasons the same picks with no age ceiling and the [season] retire_age rule, within the year's [season] retire_limit (each kind half of it; players at the retirement age first, then the original's rolls). With "no limit": every one at the age, and the original's rolls with a 4x per-pass cap. Each retiree goes the original's way: the retire list (object + 60, 0x809D2E80), and one less in its team's counts (object + 220, and + 476 for kind 1 or + 348 for kind 0, by 0x80BA016C). |

### `hle/mlb/season_schedule.cpp` (4)

Season mode game schedule from a mod (season_schedule.h): 0x80B97DC4 builds the year's schedule as the game does, then a mod's schedule/<year>.csv replaces its games before the game derives the rest.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80B97DC4` | `fn_1_622770` | 100.0 | `MLB_BuildSchedule_80B97DC4` | 339 | 0x80B97DC4: builds the year's schedule. As the original, with the mod's schedule put in between. |
| `0x80B98294` | `fn_1_622C40` | 100.0 | `MLB_PlaceAllStar_80B98294` | 320 | 0x80B98294: puts the All-Star Game in slot 0 of its day. As the original, on a day without team games. |
| `0x80BB0B78` | `fn_1_63B524` | 100.0 | `MLB_NewSeasonGame_80BB0B78` | 370 | 0x80BB0B78 (Season mode's game object): sets up a new Season mode game. As the original, with a mod's divisions applied before the standings are laid out (0x80BAF2B4). |
| `0x80BB8FC4` | `fn_1_643970` |  | `MLB_CustomLeagueCheck_80BB8FC4` | 497 | 0x80BB8FC4 (Custom League screen): checks the leagues after each move. As the original: every division needs 4 teams and the American League an even number (the game's schedule is made for even leagues), or OK is off and, for an odd league, a message says so. 15 and 15 also pass with a pack's divisions or the 15/15 option, whose schedule generator makes them a season. Called by the screen's start (return 0x80BB8C44), it first puts the teams in those divisions. |

### `hle/mlb/success_teams.cpp` (15)

Success mode's ten teams in Exhibition and Season (always on).  Found by disassembly and live probing (docs/ingenieria-inversa.md, "Equipos de Success en Exhibition"): - Team ids 0x43..0x4C are Success mode's teams (0x80C88F90); the game already draws them (logos env_scs_teamlogo01..10 through 0x807B3250, uniforms, the team select grid). - Exhibition's team list is list type 3 of 0x807BA280 (index -> team id; count table 0x80D9D2E8, read into the grid by its constructor 0x807B8D5C) and 0x807BA47C (team id -> index). - Players come from per-id-range tables: [0x8103CF88 + 4] record size, ids 400...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8059E108` | `fn_1_28AB4` | 100.0 | `MLB_ArrangeSlot_8059E108` | 756 |  |
| `0x8067275C` | `fn_1_FD108` | 100.0 | `MLB_MatchTeams_8067275C` | 525 | 0x8067275C: builds both match teams; a Success team goes the MLB way (0x80973828(side, team)). |
| `0x806C11EC` | `fn_1_14BB98` | 100.0 | `MLB_SpecialIndex_806C11EC` | 653 |  |
| `0x806EFD34` | `fn_1_17A6E0` | 100.0 | `MLB_ModelPreload_806EFD34` | 595 |  |
| `0x807B8D5C` | `fn_1_243708` |  | `MLB_TeamGrid_807B8D5C` | 480 | 0x807B8D5C (grid, list type, ...): the team select grid's constructor; it reads its list's count (0x80D9D2E8[type]) and makes a cell per place. In Exhibition the tables go in first and the count covers the ten Success teams for the call; anywhere else the list stays the original. |
| `0x807BA280` | `fn_1_244C2C` |  | `MLB_TeamListId_807BA280` | 492 | 0x807BA280 (list type, index): the team id at that place of the list. |
| `0x807BA47C` | `fn_1_244E28` |  | `MLB_TeamListIndex_807BA47C` | 504 | 0x807BA47C (list type, team id): its place in the list. |
| `0x80AE5144` | `fn_1_56FAF0` |  | `MLB_SeasonLogoTeam_80AE5144` | 940 |  |
| `0x80B312F0` | `fn_1_5BBC9C` |  | `MLB_SeasonHeaderName_80B312F0` | 951 |  |
| `0x80BA6768` | `fn_1_631114` | 100.0 | `MLB_SeasonArrangeStadium_80BA6768` | 971 |  |
| `0x80BB1764` | `fn_1_63C110` | 100.0 | `MLB_SeasonImportTeam_80BB1764` | 903 |  |
| `0x80BE1070` | `fn_1_66BA1C` | 97.4 | `MLB_TeamEntryPut_80BE1070` | 798 |  |
| `0x80BE123C` | `fn_1_66BBE8` |  | `MLB_TeamEntryCommit_80BE123C` | 826 |  |
| `0x80C05ED0` | `fn_1_69087C` | 98.2 | `MLB_SeasonWriteTeam_80C05ED0` | 874 |  |
| `0x80CD9F68` | `fn_1_764914` |  | `MLB_TeamSelectPanel_80CD9F68` | 545 | 0x80CD9F68 (screen, side, team, variant, uniform, ...): the team select's VS panel for a side. For a team that is not Arrange or Mii, its mascot takes the uniform 0x806F0670(team - 1, variant), the MLB table: a Success id lands in Success's own descriptors (index 68 on) but four teams off (Green Apples wore the Monkeys'). Afterwards the mascot ([screen + 0xC9A0 + side * 4]) gets the team's own, as a match does: 0x80D56A60[team - 0x43] -> 0x806F06C4(uniform, 0), through 0x806DC9E8. |

### `hle/mlb/two_way.cpp` (24)

The two-way player rule ("Ohtani rule", MLB since 2022), behind [season] two_way_player: with the DH, a starting pitcher can also be the DH and keep batting after he leaves the mound.  A game's lineup is per team at 0x8103D090 + team * 12: {+0 entries, +4 players, +8 groups}. The entries are 6 bytes each: [1] roster index, [2] position (1 P .. 9 RF, 10 DH), [3] on the MLB roster, [4] in the lineup, [5] batting order (0 for the P). Each roster index appears once. The players are 0x2C bytes per roster index (+0xC the player record; record +0x62 == 1: a pitcher). The groups block (0x17 bytes) hol...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80579DF8` | `fn_1_47A4` | 100.0 | `MLB_IsPitcher_80579DF8` | 249 | 0x80579DF8 (record): the record's +0x62, 1 for pitchers. The PITCHER screen's list (0x8066D754) asks it of every starter but the P, to offer a pitcher who is the DH as the starter; when that player already is the starter (two-way), he is not offered again. |
| `0x8057BD3C` | `fn_1_66E8` | 100.0 | `MLB_MainPosition_8057BD3C` | 1615 | 0x8057BD3C (packed record): the main position (word +0x5C, bits 6..9), as the original. |
| `0x805EF2F8` | `fn_1_79CA4` | 100.0 | `MLB_PressedA_805EF2F8` | 494 | 0x805EF2F8 (pad): A pressed, as the original (0x805EEB70, button 4). On the position panel, A on Pitcher asks for the second position instead of going on; A there keeps the answer and goes on. On the main menu's PORT SETTINGS button the menu's own frame does not see A (mainmenu_port.cpp). |
| `0x805EF300` | `fn_1_79CAC` | 100.0 | `MLB_PressedB_805EF300` | 511 | 0x805EF300 (pad): B pressed (button 5). While asking for the second position, B goes back to the main one, Pitcher selected. |
| `0x805F1040` | `fn_1_7B9EC` | 100.0 | `MLB_LineupGroups_805F1040` | 212 | 0x805F1040 (team): the team's groups. Season mode's backup (0x80B6BC64, the call returning to 0x80B6BCE4, its backup in r31 + 8) copies them next: the entries past 40 are kept then. |
| `0x805F10A4` | `fn_1_7BA50` | 100.0 | `MLB_LineupSetGroups_805F10A4` | 226 | 0x805F10A4 (team, groups): sets a team's groups; from a backup, it also puts back the entries past 40. |
| `0x8066CD74` | `fn_1_F7720` | 75.4 | `MLB_LineupBackupGroups_8066CD74` | 202 | 0x8066CD74 (backup, groups): copies the groups into the backup (+0xF0), and keeps the entries past 40. |
| `0x80886C08` | `fn_1_3115B4` | 99.4 | `MLB_LineupSwap_80886C08` | 164 | 0x80886C08 (team, i, j, sort): swaps two lineup entries, then sorts them (sort != 0) and rebuilds the groups, as the original; with the two-way player rule the swap may keep one player in both the P and the DH entries (see above). |
| `0x80887900` | `fn_1_3122AC` | 100.0 | `MLB_AutoLineup_80887900` | 745 |  |
| `0x80977244` | `fn_1_401BF0` | 100.0 | `MLB_AdvantagesEnter_80977244` | 1688 |  |
| `0x809772CC` | `fn_1_401C78` |  | `MLB_AdvantagesUpdate_809772CC` | 1690 |  |
| `0x809BD278` | `fn_1_447C24` | 100.0 | `MLB_ShopTabs_809BD278` | 1344 |  |
| `0x809DF54C` | `fn_1_469EF8` | 100.0 | `MLB_PracticeAlone_809DF54C` | 1296 |  |
| `0x80A21160` | `fn_1_4ABB0C` |  | `MLB_CreationGrowth_80A21160` | 1729 | The finalizer calls this after pitching abilities and before building growth from the record. |
| `0x80A2F88C` | `fn_1_4BA238` | 100.0 | `MLB_LifeIsPitcher_80A2F88C` | 1544 |  |
| `0x80A367A0` | `fn_1_4C114C` | 100.0 | `MLB_PositionCursor_80A367A0` | 525 | 0x80A367A0 (panel): the cursor moved, or A confirmed: marks the panel and sets the main position, as the original; not while asking for the second position, and Pitcher when it was answered. |
| `0x80A3E79C` | `fn_1_4C9148` |  | `MLB_ShopStock_80A3E79C` | 1333 |  |
| `0x80A53244` | `fn_1_4DDBF0` | 100.0 | `MLB_WeaknessEnter_80A53244` | 1692 |  |
| `0x80A532A8` | `fn_1_4DDC54` |  | `MLB_WeaknessUpdate_80A532A8` | 1694 |  |
| `0x80A5B1F4` | `fn_1_4E5BA0` | 100.0 | `MLB_SetAptitude_80A5B1F4` | 552 |  |
| `0x80B06888` | `fn_1_591234` | 100.0 | `MLB_IsPitcherById_80B06888` | 1580 | 0x80B06888 (id): whether that player is a pitcher (0x8085E988 == 1), as the original. The practice screen's update (0x8098B860, returning to 0x8098B994) asks it each frame to show its pitcher or its batter ability panel (0x8097DEFC): for the two-way MLB Life player, the drills picked with X. |
| `0x80B599F0` | `fn_1_5E439C` | 100.0 | `MLB_ScriptText_80B599F0` | 1403 | 0x80B599F0 (interpreter, text id): the text's string, as the original (0x80B5BEB8 with the bank's descriptor); the role question's own texts in its copies. |
| `0x80B5C0E4` | `fn_1_5E6A90` | 100.0 | `MLB_ScriptStart_80B5C0E4` | 1384 | 0x80B5C0E4 (interpreter): readies its script, as the original: the bank's descriptor (virtual +0x20) gives the pack and its script table, and the script's code goes to +0x40. The manager's talk with a two-way MLB Life player gets the copy with the role question instead. |
| `0x80B5C334` | `fn_1_5E6CE0` | 100.0 | `MLB_ScriptJump_80B5C334` | 1428 | 0x80B5C334 (interpreter, pc): jumps, as the original (+0x4C the PC, +0x48 its word); a copy jumping to one of its answers is the player's choice. |

### `hle/mlb/viewer_scene.cpp` (1)

MLB Power Pros 2008 (RL8E54) game-specific native: the match's per-frame update (0x808816C8), for the stadium viewer's still match.  The original calls 0x8088175C(match) and then 0x808661BC(match), which runs the match's state tree (0x80866EA4: pitch, batting, fielding and the camera director all hang from it). Decompiled here; in the stadium viewer, once the stadium is on screen, the state tree is skipped: players, ball and play stop, while the stadium (crowd, flags) keeps animating, since it updates outside that tree.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x808816C8` | `fn_1_30C074` | 100.0 | `MLB_MatchFrame_808816C8` | 40 |  |

## Juego: misma lógica, ejecutada en nativo (5)

### `hle/mlb/envmap_natives.cpp` (1)

a native 0x8000D770, the CPU sphere-map pass, the hottest game function of a match on the Switch main thread (run 5 profile: 4.1% self plus ~0.8% in the sqrt native it calls once per vertex).  void EnvMapCoords(Model* m) (only caller 0x8000CD0C): for every vertex of every mesh of m->shape (m+0x18) it computes a sphere-map texture coordinate pair. Per vertex: p = M * pos (PSMTXMultVec), n = R * nrm (PSMTXMultVec with the translation column zeroed, or PSMTXMultVecSR on the same skinning matrix), p normalized (PSVECNormalize 0x800635B4: frsqrte and one Newton-Raphson step), r = p - 2 (p.n) n, r.z...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8000D770` | `fn_8000D770` |  | `MLB_EnvMapCoords_8000D770` | 537 |  |

### `hle/mlb/light_natives.cpp` (1)

a native 0x80061220, the per-mesh light colours of the model draw (P29 profile, heavy windows: 0.19 ms/frame self, plus ~0.15 ms in the callees below).  void LightColors(?, Material* m) runs per mesh while the byte at r13-28816 (0x8031AFD0, set by 0x80060C60) is set. Ambient: the bytes m+4..m+6 go to floats through the magic-number trick (stw 0x43300000 / stw byte / lfd, fsubs the double at r2-30888), fmuls the scale at r2-30896, the float at r2-30892 is the fourth component; the four are multiplied by the table at 0x802B5910 (leaf 0x800562E4) and passed to 0x800459DC(gfx, v), gfx = [r13-30108...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80061220` | `fn_80061220` |  | `MLB_LightColors_80061220` | 411 |  |

### `hle/mlb/msl_natives.cpp` (2)

native leaves for two MSL routines, ported from the Switch build (tools/patches/wiicompiled-switch*.patch, phase 21) to the desktop builds. PC profile (match benchmark, Ryzen 5 5500): 0.70% + 0.35% of the main thread's samples, ~3% of its busy time.  __ieee754_sqrt (0x80126AE8, reached through sqrt at 0x80128FD0) is fdlibm's bit-by-bit loop: 54 iterations of integer work plus its frame stores. Its rounding test compares the constant 1.0 (r2-28672) with itself, so it always rounds to nearest, whatever FPSCR[RN] says, and fdlibm rounded to nearest is the correctly rounded root for every positive...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80006508` | `fn_80006508` |  | `MLB_FillMem_80006508` | 231 | void __fill_mem(void* dst, int value, unsigned long count) |
| `0x80126AE8` | `fn_80126AE8` |  | `MLB_Sqrt_80126AE8` | 220 | double __ieee754_sqrt(double x): f1 in, f1 out; errno (r13-26456) = EDOM for NaN, infinities and negatives. |

### `hle/mlb/reverb_natives.cpp` (1)

a native 0x800BC3AC, the AXFX "ReverbHi" processing callback (AXFXReverbHiCallback 0x800BC0E8 is a single branch to it). Run 11 profile: 4.2% of the Switch main thread, the hottest audio function. Ported to the desktop builds from the Switch patch (phase 43, C5): on the PC match benchmark it is ~3% of the main thread's busy time.  void Reverb(int32_t** bufs /* r3: L, R, S */, Work* w /* r4 */) runs once per AX aux frame (__AXOutNewFrame 0x800BA0D4, from the audio DMA callback: 96 samples = 3 ms, ~5.6 calls per video frame). If w+0x10C is nonzero it clears bit 1 there and returns. Otherwise, pe...

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800BC3AC` | `fn_800BC3AC` |  | `MLB_ReverbHi_800BC3AC` | 499 |  |

## Plataforma: SDK y hardware de Wii (276)

### `hle/audio/audio.cpp` (20)

Max completed 3 ms DMA blocks delivered per tick. Draining several at once catches up backlog from a long frame without letting a large stall spiral into an unbounded loop.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8009BF94` | `fn_8009BF94` |  | `AIClockInit_801A1138` | 150 |  |
| `0x8009C1B4` | `fn_8009C1B4` |  | `OSInitAudioSystem_801A1358` | 162 |  |
| `0x8009C37C` | `fn_8009C37C` |  | `OSStopAudioSystem_801A1520` | 176 |  |
| `0x800B83F0` | `fn_800B83F0` | 100.0 | `AIRegisterDMACallback_80123f88` | 291 | AIRegisterDMACallback stores the callback in the guest global at 0x80386480. Returns the old callback pointer. |
| `0x800B8434` | `fn_800B8434` |  | `AIInitDMA_80123fcc` | 272 |  |
| `0x800B84B0` | `fn_800B84B0` | 100.0 | `AIStartDMA_80124048` | 308 | AIStartDMA toggles the AI DMA control register on hardware. Keep the guest-visible DMA state here and let the VI tick advance the hardware boundary. |
| `0x800B84C4` | `fn_800B84C4` | 100.0 | `AIGetDMABytesLeft_8012405c` | 316 |  |
| `0x800B84D4` | `fn_800B84D4` | 100.0 | `AIGetDMAStartAddr_8012406c` | 323 |  |
| `0x800B84EC` | `fn_800B84EC` | 100.0 | `AIGetDMALength_80124084` | 330 |  |
| `0x800B84FC` | `fn_800B84FC` | 100.0 | `AICheckInit_80124094` | 220 |  |
| `0x800B8504` | `fn_800B8504` |  | `AIInit_801240b0` | 211 |  |
| `0x800C16F8` | `fn_800C16F8` | 100.0 | `DSPCheckMailToDSP_8015d3fc` | 358 |  |
| `0x800C1708` | `fn_800C1708` | 100.0 | `DSPCheckMailFromDSP_8015d40c` | 364 |  |
| `0x800C1718` | `fn_800C1718` |  | `DSPReadMailFromDSP_8015d41c` | 370 |  |
| `0x800C172C` | `fn_800C172C` |  | `DSPSendMailToDSP_8015d430` | 344 |  |
| `0x800C1740` | `fn_800C1740` |  | `DSPInit_8015d444` | 229 |  |
| `0x800C1800` | `fn_800C1800` | 100.0 | `DSPCheckInit_8015d504` | 236 |  |
| `0x800C1808` | `fn_800C1808` |  | `DSPAddTask_8015d50c` | 242 |  |
| `0x800C1878` | `fn_800C1878` | 100.0 | `DSPAssertTask_8015d57c` | 376 |  |
| `0x800C1F5C` | `fn_800C1F5C` |  | `__DSP_boot_task_8015dc60` | 250 |  |

### `hle/gx/gx_copy.cpp` (8)

gx_copy.cpp - Framebuffer Copy Operations

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800C5A84` | `fn_800C5A84` |  | `GX__SetDispCopySrc_8016f438` | 77 |  |
| `0x800C5AC4` | `fn_800C5AC4` |  | `GX__SetTexCopySrc_8016f478` | 91 |  |
| `0x800C5B04` | `fn_800C5B04` |  | `GX__SetDispCopyDst_8016f4b8` | 80 |  |
| `0x800C5B28` | `fn_800C5B28` |  | `GX__SetTexCopyDst_8016f4dc` | 98 |  |
| `0x800C6000` | `fn_800C6000` |  | `GX__SetCopyFilter_8016fa40` | 106 |  |
| `0x800C61E4` | `fn_800C61E4` | 100.0 | `GX__SetDispCopyGamma_8016fc24` | 109 |  |
| `0x800C61F8` | `fn_800C61F8` |  | `GX__CopyDisp_8016fc38` | 141 |  |
| `0x800C6334` | `fn_800C6334` |  | `GX__CopyTex_8016fd74` | 168 |  |

### `hle/gx/gx_dl.cpp` (1)

The display-list scan cache validates a cached scan against the live guest bytes with a 64-bit XXH3 digest (see GxDisplayListScanCache::CanReuse).

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800C89E4` | `fn_800C89E4` |  | `GX__CallDisplayList_80172f64` | 1495 |  |

### `hle/gx/gx_indirect.cpp` (6)

gx_indirect.cpp - Indirect Texture / Bump Mapping

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800C77B0` | `fn_800C77B0` |  | `GX__SetTevIndirect_801717ac` | 45 |  |
| `0x800C7818` | `fn_800C7818` |  | `GX__SetIndTexMtx_80171814` | 25 |  |
| `0x800C796C` | `fn_800C796C` |  | `GX__SetIndTexCoordScale_80171968` | 19 |  |
| `0x800C7A70` | `fn_800C7A70` |  | `GX__SetIndTexOrder_80171a6c` | 14 |  |
| `0x800C7B3C` | `fn_800C7B3C` |  | `GX__SetNumIndStages_80171b38` | 9 |  |
| `0x800C7B5C` | `fn_800C7B5C` |  | `GX__SetTevDirect_80171b58` | 32 |  |

### `hle/gx/gx_init.cpp` (8)

gx_init.cpp - GX Initialization and FIFO Management

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800C25CC` | `fn_800C25CC` |  | `GX__Init_8016b850` | 86 |  |
| `0x800C36C8` | `fn_800C36C8` |  | `GX__SetCPUFifo_8016c94c` | 95 |  |
| `0x800C38A8` | `fn_800C38A8` |  | `GX__SetGPFifo_8016cb2c` | 98 |  |
| `0x800C3B38` | `fn_800C3B38` |  | `__GX__SaveFifo_8016cdbc` | 101 |  |
| `0x800C4BBC` | `fn_800C4BBC` |  | `GX__Flush_8016e654` | 233 |  |
| `0x800C5444` | `fn_800C5444` |  | `__GX__PEInit_8016ee14` | 162 |  |
| `0x800C8880` | `fn_800C8880` |  | `GX__BeginDisplayList_80172e00` | 189 |  |
| `0x800C8934` | `fn_800C8934` |  | `GX__EndDisplayList_80172eb4` | 226 |  |

### `hle/gx/gx_lighting.cpp` (5)

gx_lighting.cpp - Lighting and Channel Control

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800C64E0` | `fn_800C64E0` |  | `GX__LoadLightObjImm_80170320` | 71 |  |
| `0x800C655C` | `fn_800C655C` |  | `GX__SetChanAmbColor_8017039c` | 82 |  |
| `0x800C6634` | `fn_800C6634` |  | `GX__SetChanMatColor_80170474` | 89 |  |
| `0x800C670C` | `fn_800C670C` |  | `GX__SetNumChans_8017054c` | 92 |  |
| `0x800C6730` | `fn_800C6730` |  | `GX__SetChanCtrl_80170570` | 97 |  |

### `hle/gx/gx_pixel.cpp` (14)

gx_pixel.cpp - Pixel Processing, Blending, and Fog

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800C59E8` | `fn_800C59E8` |  | `GX__SetCullMode_8016f3b8` | 82 |  |
| `0x800C5A2C` | `fn_800C5A2C` |  | `GX__SetCoPlanar_8016f3e0` | 85 |  |
| `0x800C8038` | `fn_800C8038` |  | `GX__SetAlphaCompare_80172088` | 70 |  |
| `0x800C8070` | `fn_800C8070` |  | `GX__SetZTexture_801720c0` | 73 |  |
| `0x800C827C` | `fn_800C827C` |  | `GX__SetFog_801722cc` | 64 |  |
| `0x800C85CC` | `fn_800C85CC` |  | `GX__SetBlendMode_8017277c` | 12 |  |
| `0x800C861C` | `fn_800C861C` |  | `GX__SetColorUpdate_801727cc` | 17 |  |
| `0x800C8648` | `fn_800C8648` |  | `GX__SetAlphaUpdate_801727f8` | 22 |  |
| `0x800C8674` | `fn_800C8674` |  | `GX__SetZMode_80172824` | 31 |  |
| `0x800C86A8` | `fn_800C86A8` |  | `GX__SetZCompLoc_80172858` | 36 |  |
| `0x800C86D8` | `fn_800C86D8` |  | `GX__SetPixelFmt_80172888` | 45 |  |
| `0x800C8780` | `fn_800C8780` |  | `GX__SetDither_80172930` | 50 |  |
| `0x800C87AC` | `fn_800C87AC` |  | `GX__SetDstAlpha_8017295c` | 55 |  |
| `0x800C8FAC` | `fn_800C8FAC` |  | `GX__SetClipMode_8017351c` | 88 |  |

### `hle/gx/gx_stubs.cpp` (12)

============================================================================ FIFO Write Helpers ============================================================================

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800C249C` | `fn_800C249C` |  | `__GX__InitRevisionBits_8016b720` | 56 |  |
| `0x800C4C18` | `fn_800C4C18` | 100.0 | `GX__ResetWriteGatherPipe_8016e6b0` | 130 |  |
| `0x800C4F64` | `fn_800C4F64` |  | `GX__SetDrawSync_8016e9fc` | 28 |  |
| `0x800C50BC` | `fn_800C50BC` |  | `GX__DrawDone_8016eab0` | 43 |  |
| `0x800C53C4` | `fn_800C53C4` |  | `GX__FinishInterruptHandler_8016ed94` | 37 |  |
| `0x800C54A8` | `fn_800C54A8` |  | `GX__SetDirtyState_8016ee78` | 125 |  |
| `0x800C5C44` | `fn_800C5C44` |  | `GX__SetDispCopyFrame2Field_8016f5f8` | 94 |  |
| `0x800C5C64` | `fn_800C5C64` |  | `GX__SetCopyClamp_8016f618` | 107 |  |
| `0x800C648C` | `fn_800C648C` |  | `GX__ClearBoundingBox_8016fecc` | 116 |  |
| `0x800C72F4` | `fn_800C72F4` |  | `__GX__SetSUTexRegs_801712f0` | 66 |  |
| `0x800C745C` | `fn_800C745C` |  | `__GX__SetTmemConfig_80171458` | 72 |  |
| `0x800C7BD8` | `fn_800C7BD8` |  | `__GX__FlushTextureState_80171c28` | 78 |  |

### `hle/gx/gx_tev.cpp` (14)

gx_tev.cpp - TEV Stage Configuration

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800C7BFC` | `fn_800C7BFC` |  | `GX__SetTevOp_80171c4c` | 42 |  |
| `0x800C7C90` | `fn_800C7C90` |  | `GX__SetTevColorIn_80171ce0` | 58 |  |
| `0x800C7CD0` | `fn_800C7CD0` |  | `GX__SetTevAlphaIn_80171d20` | 64 |  |
| `0x800C7D10` | `fn_800C7D10` |  | `GX__SetTevColorOp_80171d60` | 74 |  |
| `0x800C7D68` | `fn_800C7D68` |  | `GX__SetTevAlphaOp_80171db8` | 80 |  |
| `0x800C7DC0` | `fn_800C7DC0` |  | `GX__SetTevColor_80171e10` | 91 |  |
| `0x800C7E20` | `fn_800C7E20` |  | `GX__SetTevColorS10_80171e70` | 99 |  |
| `0x800C7E84` | `fn_800C7E84` |  | `GX__SetTevKColor_80171ed4` | 106 |  |
| `0x800C7EE0` | `fn_800C7EE0` |  | `GX__SetTevKColorSel_80171f30` | 109 |  |
| `0x800C7F30` | `fn_800C7F30` |  | `GX__SetTevKAlphaSel_80171f80` | 112 |  |
| `0x800C7F80` | `fn_800C7F80` |  | `GX__SetTevSwapMode_80171fd0` | 128 |  |
| `0x800C7FBC` | `fn_800C7FBC` |  | `GX__SetTevSwapModeTable_8017200c` | 122 |  |
| `0x800C80FC` | `fn_800C80FC` |  | `GX__SetTevOrder_8017214c` | 48 |  |
| `0x800C8258` | `fn_800C8258` |  | `GX__SetNumTevStages_801722a8` | 36 |  |

### `hle/gx/gx_texture.cpp` (12)

Helper to write GXTexObj structure to guest memory in SDK format This is needed because other code may read the structure directly

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800C69B8` | `fn_800C69B8` |  | `GX__InitTexObj_801707f8` | 259 |  |
| `0x800C6BC4` | `fn_800C6BC4` | 99.0 | `GX__InitTexObjCI_80170a04` | 306 |  |
| `0x800C6C0C` | `fn_800C6C0C` |  | `GX__InitTexObjLOD_80170a4c` | 316 |  |
| `0x800C6D10` | `fn_800C6D10` | 100.0 | `GX__InitTexObjWrapMode_80170b50` | 332 |  |
| `0x800C6D24` | `fn_800C6D24` | 100.0 | `GX__InitTexObjTlut_80170b64` | 346 |  |
| `0x800C6D90` | `fn_800C6D90` |  | `GX__LoadTexObjPreLoaded_80170dc8` | 639 |  |
| `0x800C6EF4` | `fn_800C6EF4` |  | `GX__LoadTexObj_80170f2c` | 636 |  |
| `0x800C6F48` | `fn_800C6F48` |  | `GX__InitTlutObj_80170f80` | 687 |  |
| `0x800C6F70` | `fn_800C6F70` |  | `GX__LoadTlut_80170fa8` | 690 |  |
| `0x800C7114` | `fn_800C7114` |  | `GX__InvalidateTexAll_80171110` | 702 |  |
| `0x800C7184` | `fn_800C7184` |  | `GX__SetTexCoordScaleManually_80171180` | 705 |  |
| `0x800C7200` | `fn_800C7200` |  | `GX__SetTexCoordBias_801711fc` | 708 |  |

### `hle/gx/gx_transform.cpp` (14)

gx_transform.cpp - Viewport, Projection, and Matrix Functions

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800C8A9C` | `fn_800C8A9C` |  | `GX__SetProjection_8017301c` | 121 |  |
| `0x800C8B00` | `fn_800C8B00` |  | `GX__SetProjectionv_80173080` | 132 |  |
| `0x800C8B4C` | `fn_800C8B4C` |  | `GX__LoadPosMtxImm_8017310c` | 151 |  |
| `0x800C8B9C` | `fn_800C8B9C` |  | `GX__LoadPosMtxIndx_8017315c` | 159 |  |
| `0x800C8BC8` | `fn_800C8BC8` |  | `GX__LoadNrmMtxImm_80173188` | 165 |  |
| `0x800C8C70` | `fn_800C8C70` |  | `GX__LoadNrmMtxIndx3x3_801731e0` | 183 |  |
| `0x800C8CA4` | `fn_800C8CA4` |  | `GX__SetCurrentMtx_80173214` | 193 |  |
| `0x800C8CC4` | `fn_800C8CC4` |  | `GX__LoadTexMtxImm_80173234` | 190 |  |
| `0x800C8E08` | `fn_800C8E08` |  | `GX__SetViewportJitter_80173378` | 45 | Viewport and scissor go to aurora in guest EFB coordinates, mapped to the active render target exactly once inside gx::map_logical_viewport/map_logical_scissor. A prior VI origin/scale transform double-transformed menu viewports and broke 640x480 overscan, so it was removed. |
| `0x800C8E44` | `fn_800C8E44` |  | `GX__SetViewport_801733b4` | 51 |  |
| `0x800C8E70` | `fn_800C8E70` |  | `GX__GetViewportv_801733e0` | 66 |  |
| `0x800C8E90` | `fn_800C8E90` |  | `GX__SetZScaleOffset_80173400` | 80 |  |
| `0x800C8EC0` | `fn_800C8EC0` |  | `GX__SetScissor_80173430` | 109 |  |
| `0x800C8F70` | `fn_800C8F70` |  | `GX__SetScissorBoxOffset_801734e0` | 89 |  |

### `hle/gx/gx_vertex.cpp` (11)

gx_vertex.cpp - Vertex Descriptor and Attribute Functions

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800C403C` | `fn_800C403C` |  | `GX__SetVtxDesc_8016d3a4` | 58 |  |
| `0x800C447C` | `fn_800C447C` |  | `GX__ClearVtxDesc_8016dc34` | 44 |  |
| `0x800C44B0` | `fn_800C44B0` |  | `GX__SetVtxAttrFmt_8016dc68` | 125 |  |
| `0x800C4650` | `fn_800C4650` |  | `GX__SetVtxAttrFmtv_8016de08` | 136 |  |
| `0x800C4894` | `fn_800C4894` |  | `GX__SetArray_8016e32c` | 185 | Switch-artifact entry point for the same SDK function; forwards rather than repeating the body. |
| `0x800C48E4` | `fn_800C48E4` |  | `GX__SetTexCoordGen2_8016e37c` | 215 |  |
| `0x800C4B0C` | `fn_800C4B0C` |  | `GX__SetNumTexGens_8016e5a4` | 199 |  |
| `0x800C5720` | `fn_800C5720` |  | `GX__Begin_8016f0f0` | 293 |  |
| `0x800C5944` | `fn_800C5944` |  | `GX__SetLineWidth_8016f314` | 227 |  |
| `0x800C5978` | `fn_800C5978` |  | `GX__SetPointSize_8016f348` | 232 |  |
| `0x800C59AC` | `fn_800C59AC` |  | `GX__EnableTexOffsets_8016f37c` | 222 |  |

### `hle/input/kpad.cpp` (2)

KPAD HLE fed by a real Bluetooth Wii Remote. The game calls KPADRead once per frame with room for 16 KPADStatus entries and only looks at entry 0; with a Classic Controller it also calls KPADGetUnifiedWpadStatus for the raw WPADCLStatus (buttons, sticks and triggers of the extension).

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80104C4C` | `fn_80104C4C` |  | `KPAD__Read_HLE` | 241 | KPADRead: fills KPADStatus[0] for `chan` from the Bluetooth remote, returns the entry count. |
| `0x801059F8` | `fn_801059F8` |  | `KPAD__GetUnifiedWpadStatus_HLE` | 267 | KPADGetUnifiedWpadStatus: the raw WPAD status behind KPADStatus. The game reads the Classic Controller's buttons, sticks and triggers from here. The SDK fills `count` entries with the channel's recent samples (the game asks for as many as it asked KPADRead for and looks at entry 0); with one sample per frame here, every entry gets the current one. |

### `hle/input/pad.cpp` (5)

A digital button bound to L or R has no analog travel of its own. On real hardware the click only engages at full depression, so report a full pull.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800B734C` | `fn_800B734C` |  | `PAD__Reset_HLE` | 231 |  |
| `0x800B7454` | `fn_800B7454` |  | `PAD__Recalibrate_HLE` | 237 |  |
| `0x800B7560` | `fn_800B7560` |  | `PAD__Init_HLE` | 181 |  |
| `0x800B76BC` | `fn_800B76BC` |  | `PAD__Read_HLE` | 225 | PADRead: gathers every GameCube pad source for the frame and writes the statuses to guest memory. |
| `0x800B7B78` | `fn_800B7B78` | 100.0 | `PAD__ControlMotor_HLE` | 246 |  |

### `hle/input/wpad.cpp` (14)

The async WPAD entry points all report their outcome to the guest callback and then return the same value.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80108ABC` | `fn_80108ABC` |  | `WPADInitSub_HLE` | 79 |  |
| `0x80108CCC` | `fn_80108CCC` |  | `WPADInit_HLE` | 85 |  |
| `0x80108D3C` | `fn_80108D3C` | 100.0 | `WPADStartSimpleSync_HLE` | 183 |  |
| `0x80108D40` | `fn_80108D40` |  | `WPADStopSimpleSync_HLE` | 198 | due to multiplayer controller screen hle this to avoid startsyncdevice to return fail every frame causing you to get softlocked in the game |
| `0x80108D44` | `fn_80108D44` |  | `WPADSetSyncDeviceCallback_HLE` | 206 |  |
| `0x80108D50` | `fn_80108D50` |  | `WPADGetStatus_HLE` | 63 |  |
| `0x8010A08C` | `fn_8010A08C` |  | `WPADProbe_HLE` | 142 | WPADProbe: reports the extension type of a Bluetooth remote on `chan`, or no controller. |
| `0x8010A250` | `fn_8010A250` |  | `WPADGetDataFormat_HLE` | 100 | WPADGetDataFormat reads the per-channel format set by WPADSetDataFormat. Can't reuse the translated SDK implementation: it dereferences Bluetooth control blocks that HLE'd WPADInit never constructs. |
| `0x8010A298` | `fn_8010A298` |  | `WPADSetDataFormat_HLE` | 107 | WPADSetDataFormat: records the per-channel data format the game asked for. |
| `0x8010A3A0` | `fn_8010A3A0` |  | `WPADGetInfoAsync_HLE` | 160 |  |
| `0x8010A5C0` | `fn_8010A5C0` |  | `WPADControlMotor_HLE` | 149 |  |
| `0x8010A6F4` | `fn_8010A6F4` |  | `WPADControlLed_HLE` | 171 |  |
| `0x8010C998` | `fn_8010C998` | 100.0 | `WPADGetDpdSensitivity_HLE` | 69 |  |
| `0x801178EC` | `fn_801178EC` |  | `WUDGetStatus_HLE` | 91 |  |

### `hle/ios.cpp` (7)

IOS Async Stubs Synchronous IOS functions are now in hle/storage/ which provides proper NAND filesystem redirection to Dolphin's Wii directory.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800CC89C` | `fn_800CC89C` |  | `IOS_OpenAsync_HLE` | 131 | 0x801937E0 -> IOS_OpenAsync |
| `0x800CCAD4` | `fn_800CCAD4` | 90.8 | `IOS_CloseAsync_HLE` | 146 | 0x80193A18 -> IOS_CloseAsync |
| `0x800CCC3C` | `fn_800CCC3C` |  | `IOS_ReadAsync_HLE` | 152 | 0x80193B80 -> IOS_ReadAsync |
| `0x800CCE44` | `fn_800CCE44` |  | `IOS_WriteAsync_HLE` | 158 | 0x80193D88 -> IOS_WriteAsync |
| `0x800CD04C` | `fn_800CD04C` | 92.5 | `IOS_SeekAsync_HLE` | 170 | 0x80193F90 -> IOS_SeekAsync |
| `0x800CD214` | `fn_800CD214` |  | `IOS_IoctlAsync_80194158` | 113 | 0x80194158 -> IOS_IoctlAsync |
| `0x800CD5B8` | `fn_800CD5B8` | 92.6 | `IOS_IoctlvAsync_HLE` | 195 | 0x801944FC -> IOS_IoctlvAsync |

### `hle/os/os_alarm.cpp` (3)

OSAlarm queue HLE.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80087B94` | `fn_80087B94` |  | `RFLiIsWorking_HLE_800bd860` | 476 | RFLiIsWorking (RFL, the Mii library) lives here because its whole job is to pump this file's alarm queue: RFLInitRes spins on it waiting for async RFL work that only completes when the interrupt-driven alarmCheckCb_ fires. Original at 0x800BD860 reads the "working" flag at RFL manager + 0x1B34, returning 0 when the manager pointer (0x80386298) is null. |
| `0x8009B698` | `fn_8009B698` |  | `OSSetAlarm_HLE_801a0870` | 348 |  |
| `0x8009B708` | `fn_8009B708` | 100.0 | `OS__SetPeriodicAlarm_801a08e0` | 439 | HLE implementation replacing the translated version. Keeps the original field writes and InsertAlarm call but avoids the bad self-linked queue state. |

### `hle/os/os_cache.cpp` (15)

Data/instruction/locked cache maintenance HLE.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8009C448` | `fn_8009C448` |  | `Cache_Maintenance_Stub` | 222 | ---------------------------------------------------------------------------- CPU Cache Maintenance Stubs (DC/IC/LC) These are safe to no-op because the host CPU handles caching. ---------------------------------------------------------------------------- |
| `0x8009C45C` | `fn_8009C45C` |  | `DCInvalidateRange_801a1600` | 95 |  |
| `0x8009C488` | `fn_8009C488` |  | `DCFlushRange_801a162c` | 97 |  |
| `0x8009C4B8` | `fn_8009C4B8` |  | `DCStoreRange_801a165c` | 98 |  |
| `0x8009C4E8` | `fn_8009C4E8` |  | `DCFlushRangeNoSync_801a168c` | 99 |  |
| `0x8009C514` | `fn_8009C514` |  | `DCZeroRange_HLE_801a16e4` | 224 |  |
| `0x8009C540` | `fn_8009C540` |  | `Cache_Maintenance_Stub` | 225 | ---------------------------------------------------------------------------- CPU Cache Maintenance Stubs (DC/IC/LC) These are safe to no-op because the host CPU handles caching. ---------------------------------------------------------------------------- |
| `0x8009C574` | `fn_8009C574` |  | `Cache_Maintenance_Stub` | 226 | ---------------------------------------------------------------------------- CPU Cache Maintenance Stubs (DC/IC/LC) These are safe to no-op because the host CPU handles caching. ---------------------------------------------------------------------------- |
| `0x8009C584` | `fn_8009C584` |  | `Cache_Maintenance_Stub` | 227 | ---------------------------------------------------------------------------- CPU Cache Maintenance Stubs (DC/IC/LC) These are safe to no-op because the host CPU handles caching. ---------------------------------------------------------------------------- |
| `0x8009C598` | `fn_8009C598` |  | `Cache_Maintenance_Stub` | 228 | ---------------------------------------------------------------------------- CPU Cache Maintenance Stubs (DC/IC/LC) These are safe to no-op because the host CPU handles caching. ---------------------------------------------------------------------------- |
| `0x8009C69C` | `fn_8009C69C` |  | `Cache_Maintenance_Stub` | 230 | ---------------------------------------------------------------------------- CPU Cache Maintenance Stubs (DC/IC/LC) These are safe to no-op because the host CPU handles caching. ---------------------------------------------------------------------------- |
| `0x8009C6C4` | `fn_8009C6C4` |  | `LCStoreBlocks_HLE_801a18b8` | 232 |  |
| `0x8009C6E8` | `fn_8009C6E8` |  | `LCStoreData_HLE_801a18dc` | 233 |  |
| `0x8009C788` | `fn_8009C788` |  | `LCQueueWait_HLE_801a1988` | 235 |  |
| `0x8009C8E4` | `fn_8009C8E4` |  | `Cache_Maintenance_Stub` | 236 | ---------------------------------------------------------------------------- CPU Cache Maintenance Stubs (DC/IC/LC) These are safe to no-op because the host CPU handles caching. ---------------------------------------------------------------------------- |

### `hle/os/os_context.cpp` (4)

Guest OSContext bookkeeping and the OSLoadContext context switch.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8009CC70` | `fn_8009CC70` |  | `OS__SetCurrentContext_801a1e70` | 81 |  |
| `0x8009CD58` | `fn_8009CD58` |  | `OS__LoadContext_801a1f58` | 166 |  |
| `0x8009CE98` | `fn_8009CE98` |  | `OS__ClearContext_801a2098` | 79 |  |
| `0x800A3EA0` | `fn_800A3EA0` | 100.0 | `OS__GetCurrentThread_801a98b0_hle` | 82 |  |

### `hle/os/os_init.cpp` (27)

Boot/init hooks, OSFatal, and assorted hardware-init stubs.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800042E0` | `fn_800042E0` |  | `__init_hardware_80006348` | 243 |  |
| `0x80099094` | `fn_80099094` |  | `SIInit_801b2de0` | 135 | SIInit (0x801b2de0): skips MMIO setup at 0xCD006434 and controller detection. |
| `0x80099D80` | `fn_80099D80` |  | `HLE_SISetSamplingRate_801b3acc` | 137 | SISetSamplingRate (0x801b3acc): ignored, we don't emulate SI polling timing. |
| `0x80099E70` | `fn_80099E70` |  | `PPCMfhid0_8012e574` | 256 |  |
| `0x80099E78` | `fn_80099E78` |  | `PPCMthid0_8012e57c` | 259 |  |
| `0x80099E90` | `fn_80099E90` |  | `PPCMtdec_8012e594` | 272 |  |
| `0x80099E98` | `fn_80099E98` |  | `PPCSync_8012e59c` | 280 |  |
| `0x80099EB4` | `fn_80099EB4` |  | `PPCMtmmcr0_8012e5b8` | 283 |  |
| `0x80099EBC` | `fn_80099EBC` |  | `PPCMtmmcr1_8012e5c0` | 286 |  |
| `0x80099EC4` | `fn_80099EC4` |  | `PPCMtpmc1_8012e5c8` | 289 |  |
| `0x80099ECC` | `fn_80099ECC` |  | `PPCMtpmc2_8012e5d0` | 292 |  |
| `0x80099ED4` | `fn_80099ED4` |  | `PPCMtpmc3_8012e5d8` | 295 |  |
| `0x80099EDC` | `fn_80099EDC` |  | `PPCMtpmc4_8012e5e0` | 298 |  |
| `0x80099F34` | `fn_80099F34` |  | `PPCMthid2_8012e638` | 327 |  |
| `0x80099F3C` | `fn_80099F3C` |  | `PPCMfwpar_8012e640` | 331 |  |
| `0x80099F48` | `fn_80099F48` |  | `PPCMtwpar_8012e64c` | 335 |  |
| `0x80099F50` | `fn_80099F50` |  | `PPCDisableSpeculation_8012e654` | 338 |  |
| `0x80099F80` | `fn_80099F80` |  | `PPCMthid4_8012e684` | 341 |  |
| `0x8009A164` | `fn_8009A164` |  | `OS__GetConsoleType_8019f33c` | 169 | OSGetConsoleType (0x8019f33c): standard Wii = 0x12, NDEV (expanded MEM2) = 0x10000012; MKWii uses the NDEV result to enable its extra-memory heap path. |
| `0x8009B2C8` | `fn_8009B2C8` |  | `OS____PSInit_801a04a0` | 234 |  |
| `0x8009F464` | `fn_8009F464` |  | `OSFatal_HLE_801a4ec4` | 80 |  |
| `0x800A24DC` | `fn_800A24DC` |  | `OS____InitMemoryProtection_801a7dfc` | 147 | OS____InitMemoryProtection (0x801A7DFC): real version touches MMU/MMIO we don't emulate; no-op and return success so boot doesn't stall. |
| `0x800A30B0` | `fn_800A30B0` |  | `OSGetResetCode_801a8a50` | 185 | OSGetResetCode (0x801a8a50): real version reads MMIO 0xCC003024; we always report Cold Boot (0). |
| `0x800A3C0C` | `fn_800A3C0C` |  | `OSInitAlarm_RecompModLateInit_801a961c` | 27 |  |
| `0x800A5B6C` | `fn_800A5B6C` |  | `__OSInitSTM_HLE_801ab848` | 227 | __OSInitSTM (0x801AB848): real version opens /dev/stm/* handles. We stub it by writing fake handles and the success flag into the SDA (r13) block so OSResetSystem's checks pass. |
| `0x800E0DEC` | `fn_800E0DEC` |  | `BTM_IsDeviceUp_HLE_8013a300` | 109 |  |
| `0x80AA0718` | `fn_1_52B0C4` |  | `StaticRProlog_RecompModInit_8055531c` | 35 |  |

### `hle/os/os_interrupt.cpp` (21)

Interrupt masking/dispatch plus the EXI/IPC hardware stubs that hang off it.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80096AAC` | `fn_80096AAC` |  | `SetExiInterruptMask_80167e78` | 368 | ---------------------------------------------------------------------------- SetExiInterruptMask (0x80167e78): stubbed no-op, our fake EXI devices need no interrupt masking. ---------------------------------------------------------------------------- |
| `0x80096B9C` | `fn_80096B9C` |  | `EXIImm_80167f68` | 486 | RVL__EXIImm / EXIImm Address: 0x80167f68 Behavior: Performs an Immediate transfer (1-4 bytes) over EXI. Stub: Return 1 (success). If it's a read, we clear the buffer. |
| `0x80096EBC` | `fn_80096EBC` |  | `EXIDma_80168288` | 488 | RVL__EXIDma / EXIDma Address: 0x80168288 Behavior: Performs a DMA transfer over EXI. Stub: Return 1 (success). |
| `0x80096FB4` | `fn_80096FB4` |  | `EXISync_80168380` | 489 |  |
| `0x80097604` | `fn_80097604` |  | `EXISelect_801689d0` | 353 | Register the functions |
| `0x80097734` | `fn_80097734` |  | `EXIDeselect_80168b00` | 354 |  |
| `0x80097BD4` | `fn_80097BD4` |  | `EXIInit_80168fa0` | 283 | EXI: early hardware init touches Hollywood registers (0xCD00xxxx). Provide a no-op stub. |
| `0x80097E94` | `fn_80097E94` |  | `EXIUnlock_80169260` | 490 |  |
| `0x8009AF08` | `fn_8009AF08` |  | `OS__ExceptionInit_801a00e0` | 282 |  |
| `0x800A0944` | `fn_800A0944` |  | `OS__DisableInterrupts_801a65ac` | 276 | Minimal, host-side replacements for early OS interrupt/exception helpers. |
| `0x800A0958` | `fn_800A0958` |  | `OSEnableInterrupts_GuestEntry` | 278 |  |
| `0x800A096C` | `fn_800A096C` |  | `OSRestoreInterrupts_GuestEntry` | 279 | Guest-code entry points only (runtime C++ keeps calling the plain versions above). On hardware, re-enabling interrupts with a timer interrupt pending takes it at once and the interrupt return switches to the woken higher-priority thread. Guest threads here are cooperative fibers, so a due OSSleepTicks timer otherwise waits for the running thread to block: MLB's main thread can compute a whole frame without blocking and starve the 5 ms sound ticker. |
| `0x800A0990` | `fn_800A0990` |  | `__OSSetInterruptHandler_801a65f8_hle` | 284 |  |
| `0x800A09B4` | `fn_800A09B4` |  | `OS____InterruptInit_801a661c` | 280 |  |
| `0x800A0A78` | `fn_800A0A78` |  | `SetInterruptMask_801a66e0` | 281 | SetInterruptMask (0x801a66e0): stub for Hollywood interrupt controller MMIO we don't emulate. Callers loop on this until it returns 0, so always return 0 to break the loop. |
| `0x800A0CD4` | `fn_800A0CD4` |  | `OS____MaskInterrupts_801a693c` | 315 | OS____MaskInterrupts (0x801a693c): stubbed out because its verification loop reads MMIO registers we don't emulate, which would spin forever. |
| `0x800A0D54` | `fn_800A0D54` |  | `__OSUnmaskInterrupts_801a69bc_hle` | 285 |  |
| `0x800A5A80` | `fn_800A5A80` |  | `OSSetPowerCallback_801ab75c` | 485 | ---------------------------------------------------------------------------- OSSetPowerCallback (0x801AB75C): sets the power-button callback pointer in the SDA (r13); the real STM/IOS registration is stubbed. ---------------------------------------------------------------------------- |
| `0x800CC0CC` | `fn_800CC0CC` |  | `IPCReadReg_80193010` | 521 |  |
| `0x800CC0DC` | `fn_800CC0DC` |  | `IPCWriteReg_80193020` | 520 | Register the functions |
| `0x800CC534` | `fn_800CC534` |  | `IPCCltInit_80193478` | 552 | ---------------------------------------------------------------------------- IPCCltInit (0x80193478): hardware parts (interrupt handler, MMIO) are stubbed, but we still call translated IPCInit (0x80192F7C) to init the IPC buffer globals; skip it and IPCGetBufferLo/Hi return 0, so ISFS_OpenLib fails with "APP ERROR: Not enough IPC arena". ---------------------------------------------------------------------------- |

### `hle/os/os_message.cpp` (4)

OSMessageQueue HLE.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800A1AA4` | `fn_800A1AA4` |  | `OS__InitMessageQueue_HLE_801a72fc` | 42 | ============================================================================ OSMessageQueue HLE ============================================================================ |
| `0x800A1B04` | `fn_800A1B04` |  | `OS__SendMessage_HLE_801a735c` | 168 |  |
| `0x800A1BCC` | `fn_800A1BCC` |  | `OS__ReceiveMessage_HLE_801a7424` | 196 |  |
| `0x800A1CA8` | `fn_800A1CA8` |  | `OS__JamMessage_HLE_801a7500` | 218 |  |

### `hle/os/os_report.cpp` (1)

OSReport formatting/logging.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8009D2A4` | `fn_8009D2A4` |  | `OS__Report_801a25d0` | 204 | Keep the full CPU context: variadic integer arguments use r4-r10/stack while variadic floating-point arguments use f1-f8. |

### `hle/os/os_reset.cpp` (4)

0x8012E5A4 -> PPCHalt

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x80099EA0` | `fn_80099EA0` |  | `PPCHalt_8012E5A4` | 55 | 0x8012E5A4 -> PPCHalt |
| `0x8009D330` | `fn_8009D330` |  | `OS__Panic_801A2660_Cpu` | 118 | 0x801A2660 -> OS::Panic |
| `0x800A30E0` | `fn_800A30E0` |  | `OSResetSystem` | 134 | 0x801A8A80 -> OSResetSystem |
| `0x800A8778` | `fn_800A8778` |  | `Exit_801AE58C` | 153 | 0x801AE58C -> exit(int status) |

### `hle/os/os_scheduler.cpp` (2)

SelectThread scheduler, OSWakeupThread and the OSMutex primitives.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800A41CC` | `fn_800A41CC` |  | `SelectThread_801a9c08` | 446 |  |
| `0x800A5068` | `fn_800A5068` |  | `OSWakeupThread_HLE_801aaaa4` | 533 |  |

### `hle/os/os_sleep.cpp` (2)

Earliest pending sleep deadline, never later than the real one (a stale early value only costs one extra scheduler pass). Lets the interrupt-enable hooks test for a due timer without locking.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800A4F7C` | `fn_800A4F7C` |  | `OSSleepThread_HLE_801aa9b8` | 610 | OSSleepThread (0x801aa9b8) Puts the current thread to sleep on a specified wait queue. |
| `0x800A526C` | `fn_800A526C` |  | `OS__SleepTicks_HLE_801aaca8` | 451 | --------------------------------------------------------------------------- OSSleepTicks HLE - mirror the SDK behavior by suspending the current guest thread and resuming it from a host-side timer. A host sleep here starves lower-priority guest workers because the scheduler never gets control. --------------------------------------------------------------------------- |

### `hle/os/os_thread.cpp` (6)

Guest thread lifecycle HLE (fiber-backed) plus the thread-list/priority-queue helpers shared with the scheduler.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800A4448` | `fn_800A4448` |  | `OSCreateThread_HLE_801a9e84` | 401 | OSCreateThread (0x801a9e84) Creates a new guest thread and associates a host fiber with it. |
| `0x800A46B4` | `fn_800A46B4` |  | `OSExitThread_HLE_801aa0f0` | 427 |  |
| `0x800A4798` | `fn_800A4798` |  | `OSCancelThread_HLE_801aa1d4` | 469 |  |
| `0x800A4970` | `fn_800A4970` |  | `OSJoinThread_HLE_801aa3ac` | 528 |  |
| `0x800A4AB0` | `fn_800A4AB0` |  | `OSDetachThread_HLE_801aa4ec` | 558 |  |
| `0x800A4B50` | `fn_800A4B50` |  | `OSResumeThread_HLE_801aa58c` | 717 | OSResumeThread (0x801aa58c) Resumes a suspended thread, making it eligible for scheduling. |

### `hle/os/os_time.cpp` (2)

Read the 64-bit time base the way the SDK does: retry until the upper word is unchanged across the lower-word read, so a rollover in between is never observed as a jump.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800A5320` | `fn_800A5320` |  | `OS__GetTime_HLE` | 57 | OSGetTime -> returns 64-bit time base (hi in r3, lo in r4). |
| `0x800A5340` | `fn_800A5340` |  | `OS____GetSystemTime_801aad7c` | 84 | ---------------------------------------------------------------------------- OSGetSystemTime HLE - map system time structure to a 64-bit return |

### `hle/storage/dvd.cpp` (12)

Defined in hle/gx/gx_objects.cpp. DVD reads are DMA-class writes to guest RAM: the game brackets them with DCInvalidateRange (not a flush), so the GX layer's caches must be notified explicitly that these bytes changed.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800A9BF4` | `fn_800A9BF4` |  | `DVD__ReadAsyncPrio_HLE_8015e74c` | 957 | 0x8015E74C -> DVDReadAsyncPrio (internal) HLE: perform synchronous read and invoke callback immediately. |
| `0x800A9CDC` | `fn_800A9CDC` |  | `DVDReadPrio_8015E834` | 940 | 0x8015E834 -> DVDReadPrio |
| `0x800A9F7C` | `fn_800A9F7C` |  | `DVDInit_8015EA1C` | 865 | 0x8015EA1C -> DVDInit |
| `0x800ADE2C` | `fn_800ADE2C` |  | `DVD__ReadAbsAsyncPrio_HLE_801628cc` | 1022 | 0x801628CC -> DVDReadAbsAsyncPrio (internal) HLE: resolve the absolute disc offset to a host file and read it. |
| `0x800AF90C` | `fn_800AF90C` |  | `DVDCheckDevice_801643FC` | 1151 |  |
| `0x800AFD58` | `fn_800AFD58` |  | `DVDLowInit_80164848` | 1037 | 0x80164848 -> DVDLowInit |
| `0x800AFFBC` | `fn_800AFFBC` |  | `DVDLowReadDiskID_80164AAC` | 1066 | 0x80164AAC -> DVDLowReadDiskID |
| `0x800B0C18` | `fn_800B0C18` |  | `DVDLowUnencryptedRead_80165708` | 1144 | UnencryptedRead has the same completion and failure contract as DVDLowRead. |
| `0x800B0F40` | `fn_800B0F40` |  | `DVDLowInquiry_80165A30` | 1055 |  |
| `0x800B1840` | `fn_800B1840` |  | `DVDLowRead_80166330` | 1127 | 0x80166330 -> DVDLowRead (And 0x80165708 UnencryptedRead) The game calls this to read the Disk Header (offset 0) or raw data. |
| `0x800B19F0` | `fn_800B19F0` |  | `DVDLowSeek_801664E0` | 1138 | DVDLowSeek(offset, cb): host files need no head positioning; report transfer complete so DVDSeekAsync retires like on the console. |
| `0x800B1E74` | `fn_800B1E74` |  | `DVDLowClearCoverInterrupt_80166964` | 1154 |  |

### `hle/storage/nand_isfs.cpp` (7)

NAND/ISFS HLE: the IOS_* device layer.  Shared state and helpers live in nand_internal.h.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800CC9B4` | `fn_800CC9B4` |  | `NAND_IOS_Open_HLE` | 449 |  |
| `0x800CCB94` | `fn_800CCB94` | 89.5 | `NAND_IOS_Close_HLE` | 485 |  |
| `0x800CCD3C` | `fn_800CCD3C` |  | `NAND_IOS_Read_HLE` | 599 |  |
| `0x800CCF44` | `fn_800CCF44` |  | `NAND_IOS_Write_HLE` | 659 |  |
| `0x800CD12C` | `fn_800CD12C` | 92.2 | `NAND_IOS_Seek_HLE` | 676 |  |
| `0x800CD34C` | `fn_800CD34C` |  | `NAND_IOS_Ioctl_Entry_HLE` | 976 |  |
| `0x800CD69C` | `fn_800CD69C` |  | `NAND_IOS_Ioctlv_Entry_HLE` | 1370 |  |

### `hle/vi.cpp` (13)

Forward declaration for OSWakeupThread - used to wake threads on VI retrace queue

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x800B2984` | `fn_800B2984` | 100.0 | `VISetPreRetraceCallback_HLE_801b90f4` | 778 | ----------------------------------------------------------------------------- VISetPreRetraceCallback (0x801B90F4) ----------------------------------------------------------------------------- |
| `0x800B29C8` | `fn_800B29C8` | 100.0 | `VISetPostRetraceCallback_HLE_801b9138` | 796 | ----------------------------------------------------------------------------- VISetPostRetraceCallback (0x801B9138) ----------------------------------------------------------------------------- |
| `0x800B2B24` | `fn_800B2B24` |  | `__VIInit_HLE_801b9294` | 735 |  |
| `0x800B2D34` | `fn_800B2D34` |  | `VIInit_HLE_801b94a4` | 729 |  |
| `0x800B327C` | `fn_800B327C` |  | `VIWaitForRetrace_HLE_801b99ec` | 1054 |  |
| `0x800B37FC` | `fn_800B37FC` |  | `VIConfigure_HLE_801b9f6c` | 848 | ----------------------------------------------------------------------------- VIConfigure & related helpers: translate GXRenderModeObj into guest globals. ----------------------------------------------------------------------------- |
| `0x800B4234` | `fn_800B4234` |  | `VIFlush_HLE_801ba9a4` | 885 |  |
| `0x800B4348` | `fn_800B4348` |  | `VISetNextFrameBuffer_HLE_801baab8` | 900 |  |
| `0x800B43B4` | `fn_800B43B4` |  | `VISetBlack_HLE_801bab2c` | 937 |  |
| `0x800B442C` | `fn_800B442C` | 100.0 | `VIGetRetraceCount_HLE_801baba4` | 991 |  |
| `0x800B4434` | `fn_800B4434` |  | `VIGetNextField_HLE_801babac` | 1004 |  |
| `0x800B44D0` | `fn_800B44D0` |  | `VIGetCurrentLine_HLE_801bac48` | 1027 |  |
| `0x800B4620` | `fn_800B4620` |  | `VIGetDTVStatus_HLE_801bad38` | 806 | ----------------------------------------------------------------------------- VIGetDTVStatus (0x801BAD38) Reads DTV status from VI hardware (MMIO 0xCC00206E). Stub to "not ready". ----------------------------------------------------------------------------- |

## Runtime (1)

### `mlb_fielding_stick.cpp` (1)

Retain the translated decoder: it owns button flags, options and guest ABI.

| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |
|---|---|---|---|---|---|
| `0x8088540C` | `fn_1_30FDB8` |  | `MLB_FieldingDecoder` | 32 | The fielding decoder: runs only while a human moves a fielder. It returns the field pointer when it accepted the input (early exits keep the input packet pointer). The packet is common+992+port*368, one per PAD port. |

## Constantes cambiadas al traducir (85)

`translation.immediate_overrides` en `config/wiicompiled/rl8e54.yml`: el valor inmediato de esa instrucción lo da el runtime (`WiicompiledImmediate`); `expect` es el valor original.

| Dirección | Decomp (función) | Original | Para qué |
|---|---|---|---|
| `0x80B567A0` | `fn_1_5E114C` | 70 | The June draft (hle/mlb/season_draft.cpp, DraftImmediate): the class size 0x80B56748 makes (li r5) and how many entries the CPU's lists walk in 0x80B561AC (cmplwi r31). |
| `0x80B56228` | `fn_1_5E0BD4` | 70 |  |
| `0x80C39D24` | `fn_1_6C46D0` | 5 | Contract limits (hle/mlb/season_contracts.cpp, ContractImmediate; local/analysis/contracts/contratos.md). |
| `0x80C39D40` | `fn_1_6C46EC` | 30000 |  |
| `0x80C3A8DC` | `fn_1_6C5288` | 1 |  |
| `0x80B3CA28` | `fn_1_5C73D4` | 30000 |  |
| `0x80B14E80` | `fn_1_59F82C` | 30000 |  |
| `0x80976C04` | `fn_1_4015B0` | -27680 |  |
| `0x809CEB78` | `fn_1_459524` | 1 |  |
| `0x809CE658` | `fn_1_459004` | 1 |  |
| `0x80BB4A6C` | `fn_1_63F418` | 9 |  |
| `0x80BF2530` | `fn_1_67CEDC` | 9 |  |
| `0x80BF51BC` | `fn_1_67FB68` | 9 |  |
| `0x80BF52D0` | `fn_1_67FC7C` | 9 |  |
| `0x80C0CC0C` | `fn_1_6975B8` | 10 |  |
| `0x80B6F210` | `fn_1_5F9BBC` | 0 | Season mode games' DH flag (hle/mlb/season_cap.cpp, IsDhSite): 1 with the universal DH. |
| `0x80B6EF88` | `fn_1_5F9934` | 0 |  |
| `0x80B4A7A0` | `fn_1_5D514C` | 2007 | Year sites (tools/season_cap_sites.py --years): with no limit they move with the year offset. 0x80B4A730, the season's year for a date: 2007 or 2008 + index, at least 2008. |
| `0x80B4A7AC` | `fn_1_5D5158` | 2008 |  |
| `0x80B4A7B0` | `fn_1_5D515C` | 2008 |  |
| `0x80B4A7B4` | `fn_1_5D5160` | 2008 |  |
| `0x8087B808` | `fn_1_3061B4` | 2008 |  |
| `0x8087E3B8` | `fn_1_308D64` | 2008 |  |
| `0x80ADC658` | `fn_1_567004` | 2008 |  |
| `0x80B4AF20` | `fn_1_5D58CC` | 28 | The calendar clamps the 2-digit year (index + 8) to 28 before its day-of-week formula. |
| `0x80B4AF24` | `fn_1_5D58D0` | 28 |  |
| `0x80B4B148` | `fn_1_5D5AF4` | 28 |  |
| `0x80B4B14C` | `fn_1_5D5AF8` | 28 |  |
| `0x80B4B30C` | `fn_1_5D5CB8` | 28 |  |
| `0x80B4B310` | `fn_1_5D5CBC` | 28 |  |
| `0x80B4B644` | `fn_1_5D5FF0` | 28 |  |
| `0x80B4B648` | `fn_1_5D5FF4` | 28 |  |
| `0x80B4B7E8` | `fn_1_5D6194` | 28 |  |
| `0x80B4B7EC` | `fn_1_5D6198` | 28 |  |
| `0x80B4BF60` | `fn_1_5D690C` | 28 |  |
| `0x80B4BF64` | `fn_1_5D6910` | 28 |  |
| `0x80B4C0F8` | `fn_1_5D6AA4` | 28 |  |
| `0x80B4C0FC` | `fn_1_5D6AA8` | 28 |  |
| `0x80B4C8C0` | `fn_1_5D726C` | 28 |  |
| `0x80B4C8C4` | `fn_1_5D7270` | 28 |  |
| `0x80B4CA44` | `fn_1_5D73F0` | 28 |  |
| `0x80B4CA48` | `fn_1_5D73F4` | 28 |  |
| `0x80B4CBC8` | `fn_1_5D7574` | 28 |  |
| `0x80B4CBCC` | `fn_1_5D7578` | 28 |  |
| `0x80BAFBAC` | `fn_1_63A558` | 8 | The season of a date (0x80B4A7DC) + 8, the 2-digit year of event dates (tools/season_cap_sites.py --years). |
| `0x80BAFBF0` | `fn_1_63A59C` | 8 |  |
| `0x80BAFC34` | `fn_1_63A5E0` | 8 |  |
| `0x80BAFD08` | `fn_1_63A6B4` | 8 |  |
| `0x80BAFD48` | `fn_1_63A6F4` | 8 |  |
| `0x80BAFD74` | `fn_1_63A720` | 8 |  |
| `0x80BAFE6C` | `fn_1_63A818` | 8 |  |
| `0x80BAFEAC` | `fn_1_63A858` | 8 |  |
| `0x80BAFED8` | `fn_1_63A884` | 8 |  |
| `0x80BB0014` | `fn_1_63A9C0` | 8 |  |
| `0x80BB0054` | `fn_1_63AA00` | 8 |  |
| `0x80BB0080` | `fn_1_63AA2C` | 8 |  |
| `0x80A3873C` | `fn_1_4C30E8` | 8 |  |
| `0x809803B0` | `fn_1_40AD5C` | 2008 | MLB Life paydays (0x80980348): the shown year == / > 2008 (the first season). |
| `0x80980634` | `fn_1_40AFE0` | 2008 |  |
| `0x80A02F5C` | `fn_1_48D908` | 107 |  |
| `0x809AD3AC` | `fn_1_437D58` | -107 |  |
| `0x80979F44` | `fn_1_4048F0` | 89 | MLB Career's birth-date picker (0x80979E88): default and last year 1989, first 1968, as year - 1900. |
| `0x80979F50` | `fn_1_4048FC` | 89 |  |
| `0x80979F54` | `fn_1_404900` | 68 |  |
| `0x807B8CD8` | `fn_1_243684` | 3344 | Team select grid (vtable 0x80D9D388): one cell pointer per list place in a fixed array at +0x4D0 (68 places). With Success teams in Exhibition the runtime moves the array to the end of a larger object, so the list fits ten more places (hle/mlb/success_teams.cpp, GridImmediate). |
| `0x807B9194` | `fn_1_243B40` | 68 |  |
| `0x807B8EC0` | `fn_1_24386C` | 1232 |  |
| `0x807B8F58` | `fn_1_243904` | 1232 |  |
| `0x807B9160` | `fn_1_243B0C` | 1232 |  |
| `0x807B9188` | `fn_1_243B34` | 1232 |  |
| `0x807B95D4` | `fn_1_243F80` | 1232 |  |
| `0x807B95E4` | `fn_1_243F90` | 1232 |  |
| `0x807B95F8` | `fn_1_243FA4` | 1232 |  |
| `0x807B9624` | `fn_1_243FD0` | 1232 |  |
| `0x807B9628` | `fn_1_243FD4` | 1232 |  |
| `0x807B9638` | `fn_1_243FE4` | 1232 |  |
| `0x807B9668` | `fn_1_244014` | 1232 |  |
| `0x807B98C0` | `fn_1_24426C` | 1232 |  |
| `0x807B98D0` | `fn_1_24427C` | 1232 |  |
| `0x807BA128` | `fn_1_244AD4` | 1232 |  |
| `0x807BA178` | `fn_1_244B24` | 1232 |  |
| `0x807BA214` | `fn_1_244BC0` | 1232 |  |
| `0x807BB4F0` | `fn_1_245E9C` | 1232 |  |
| `0x807BB5B0` | `fn_1_245F5C` | 1232 |  |
| `0x807BB600` | `fn_1_245FAC` | 1232 |  |
