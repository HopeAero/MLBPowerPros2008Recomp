# Pawapuro 2026 edit parts

[Español](../pp2026-partes.md)

Run from the repository root with Python 3.12, NumPy and Pillow with BC7 support. Use an already extracted, decrypted and decompressed `PM_D_EDIT.CHK`. Keep the input and all exports private.

```powershell
python -I tools/pp2026/pp2026_parts.py list local/pp2026/chk/PM_D_EDIT.CHK
python -I tools/pp2026/pp2026_parts.py export local/pp2026/chk/PM_D_EDIT.CHK local/pp2026/out/hair_low --kind hair --head 0 --lod low --limit 20
python -I tools/pp2026/test_pp2026_parts.py
```

The inventory gives one line per model or texture. Filters are optional and exact. The limit applies after filtering, in container order. Use `hair` for regular styles, `hair_L`, `hair_R`, `hair_met` for variants and `hair_ring` for rings. Heads range from 0 to 4. The CLI calls the `s_` set `low` and the other set `high`. Most pairs have identical geometry. The role of `s_` in the game is unconfirmed.

Export accepts only `local/pp2026/out/` and its subdirectories. Rerunning replaces files with the same names. Keep each OBJ, MTL and PNG together. Import the OBJ in Blender and use Material Preview. Positions stay in source coordinates. The PNG is the base map. In-game tint, lighting and transparency settings are outside this conversion.

## CHK layout

Offsets are hexadecimal. Integers are little-endian u32 unless stated otherwise. These observations cover the edit archive with 3,980 models and 3,185 textures.

| File offset | Field |
|---|---|
| `00`, `0C` | CHK signature with a trailing space, total file size |
| `10`, `14`, `18` | First descriptor record, first binary payload, record count |
| `1C` | One payload size per record. Sum preceding sizes to locate a payload relative to the first one. |

Each record starts with an eight-digit decimal ASCII ordinal. At `+08` is the padded record size and at `+0C` the descriptor size including a trailing marker byte. The descriptor starts at `+10`. A 16-byte CHUNKEND record separates the descriptors from the payloads.

## GEOX

Offsets here start at GEOX. At `+04` is the descriptor size, at `+08` the GADR offset, at `+0C` the layout. Six float32 values at `+14` give the corners in order (max X, min Y, min Z), (min X, max Y, max Z). The byte at `+2F` gives the ASCII name length at `+30`. A name can fill its field without a terminator.

GADR `+1C` gives the byte offset of the indices **within this payload**. Vertices start at payload offset zero.

| Layout | Stride | Vertex fields |
|---|---|---|
| P | 12 bytes | float32 XYZ at `00` |
| PVUD | 32 bytes | float32 XYZ at `00`, float16 normal XYZ at `0C`, float16 UV at `14`. The last eight bytes are unused by the converter. |

Sections advance by their size at `+04` until EOGE. VTX and STRP counts are at `+08`. Sum VTX counts for the vertex buffer. Each STRP is a separate strip of uint16 indices into that buffer. Alternate winding on every step, including repeated indices, then discard zero-area faces. No restart value was observed. For faces with LODI, select its first (start, count) pair at `+18` in index units to avoid superimposing levels. Hair 1/095 has two MAT/VTX/STRP groups. Both use the same preview map.

For P, the converter matches PVUD vertices by order and position. Hair 054 uses a matching prefix. Some beards match head 0 exactly. The head 1 hair 096 side pieces have matching indices but moved vertices, so they reuse UVs and get area-weighted normals. The exporter normalizes normals and writes OBJ texture coordinates as (U, 1−V). Zero normals only occurred on unused vertices.

## NX surface and colour selection

Offsets start at `NX  SUR `. The value at `+0C` appears as eight hex characters at `+10`. The remaining name at `+18` can lose leading characters. The tool restores the common `EDIT_tex_` prefix from the surviving suffix.

| Offset | Field |
|---|---|
| `30`, `34`, `38` | Width, height, mip count |
| `44`, `60` | Format code, payload size including mips |
| `88` | Array of mip offsets within the payload. Mip zero starts at zero. |
| `CC` | Log base 2 of the block height in GOBs |

All 1,063 base maps use `0x4B` (BC7). Only mip zero is decoded. A 4×4 pixel block takes 16 bytes. A 64-byte × 8-row GOB holds 4×8 blocks. Tiles run across the image, each stacking the indicated number of GOBs vertically. Within a GOB the block address bits from high to low are X1, Y2, Y1, X0, Y0, followed by four byte bits. Pillow decodes the resulting row-major blocks to RGBA.

MAT fields did not identify a texture. The converter pairs hair by style ID across heads and variants using the `bsm` suffix. It also accepts `dfs`, absent here. Other parts use matching names where possible, skin for the face and the first accessory ID for acc_eikan. Eye and brow expressions and some shared frames and lenses have ambiguous mappings. For those, the CLI warns and uses a representative map named in the MTL. Those non-hair choices still need runtime confirmation.

## Fitting hair to the 2008 head

Run from the repository root with the EDIT file in `local/pp2026/chk/` and the extracted character packs in `local/analysis/animations/character/`. The tests use synthetic data. Keep all models, fit data and previews in `local/pp2026/out/`.

```powershell
python -I tools/pp2026/hair_pj7m.py fit
python -I tools/pp2026/hair_pj7m.py build 001 local/pp2026/out/pM_U_hair_001.pj7m
python -I tools/pp2026/hair_pj7m.py pack local/pp2026/out/set1 9=53 15=28   # 2008 = 2026
python -I tools/pp2026/hair_pj7m.py preview 001 --met --stock-hair 15 local/pp2026/out/render_fix_001.png
python -I tools/pp2026/test_hair_pj7m.py
```

`build` and `preview` accept `--lod up|middle|long`, `--colour 0..13` and `--colour2`; `--met` only swaps the cap for the helmet in the preview. The 14 styles with a mesh for headgear (`_met`: 045, 046, 049, 053, 061, 068, 072, 079, 081, 116, 118, 121, 124, 132) always use it: a 2008 player is never bare-headed, and the other mesh left the nape bald (045, 068). `pack` makes the folder of replacements: `01.pj7m`…`21.pj7m`, one per hairstyle of the game.

### Fit in head space

`fit` writes `fit.json`. Builds recompute the same transform. Both models use +Y up and +Z forward. Compare `EDIT_model_face_0.geo` with mesh 0 of `pM_U_head_cap`, excluding the brim and outlines. The X spans give a uniform scale of 7.591 / 0.751003 ≈ **10.107821**. Align the chin minima and the midpoints of the Z bounds, keeping X centered. Apply **p′ = 10.107821 p + (0, 0.049663, −0.024707)**. The attachment takes the head's final matrix. Baking in another node 17 rotation would turn the hair twice.

Mesh 2 gives a twelve-sided crown centered at Z ≈ 0.045 with apothem 3.846. What goes past Y = 1.32 is tucked inside the crown with a clearance of 0.03. Left as they come: the separate pieces away from the head (the ponytails of 038, 040, 050) and the volume of an afro, told apart because most of its surface above the rim is beyond 1.25 radii (053: 71%; the next one, 12%). The three pieces of 047's braid are apart in 2026 and are joined without deforming them. There is no black outline: the locks are open surfaces and its inside would show. Automatic check of the 139 styles (three views): no new black areas, tears or detached pieces.

### Why a dark band appeared

The 2008 game draws the head at character offset `+0x550` and hair at `+0xF50`, both using the same ordinary pose. The selector at `0x806D8F7C` uses the style at `+0x1BA8` and a headgear variant. Skipping the head leaves that hair visible. Adding `pM_hair15` from `PWM_mdl_main_Parts.pack` to the offline depth test reproduced the notches with the previous 001 model. Use `--stock-hair 15` to include this dark comparison mesh. The new fit clears the tested rear views of 15–18. Some oblique views still expose stock hair. Only suppressing the corresponding stock draw when replacing it would remove this dependency. The runtime is unchanged.

### Hair shading

In the EDIT archive, 001 has a grayscale BC7 `bsm` (128×128, every alpha 255) and two BC5 maps (32×32, `nrm` RG = 126,126 and `spe` RG = 255,217). The NVN format at +0x7C is 0x4D or 0x4B respectively. No separate mask was found. The loader at `0x7102B0F090` reads the digit in MAT0 as slot 0. The cached `player_sl_n_p_bns_hair_vs_fs` pipeline uses backface culling and depth writes with blending disabled. Its shader multiplies base RGB by a mix of the two edit colors, weighting the first by base alpha. For 001 only the first contributes. The mesh forms one open surface.

### Standalone PJ7M

The big-endian header starts at zero. Resolve each `0x40000000 | offset` reference relative to this file before drawing. The type 9 root points to a single rigid node, scene flags `0x37` and separate texture and palette tables with zero terminators. Display lists and arrays are 32-byte aligned. GX triangles (`0x90`) use matrix byte 0 and four u16 indices for float32 position and normal, white RGBA8 and float32 UV in top-origin order. The material and texmap use Up cap slot 0 with adjusted dimensions. For other styles Up and Middle retain the reversed 0.09 outline using cap material 4. The writer may split each layer into several meshes.

The C8 texture uses 8×4 blocks. Its indices keep the pair (grey, weight of the first colour), so they serve any colour: at the end of the file go 14 RGB5A3 palettes of 512 bytes, one per 2008 hair colour, and a 16-byte trailer (`HCOL`, count, offset of the first, 0). Each tint is the median RGB of the opaque pixels of its Parts texture (`0x483E0`, stride `0x4040`).

### In the game

Patch `wiicompiled-head-extra` (`hle/mlb/head_extra.cpp`), off by default. With `MLBPP_HEAD_EXTRA=1` and `MLBPP_HEAD_EXTRA_DIR=<folder>`, each `NN.pj7m` replaces the game's hairstyle NN: a player who has it (`+0x1BA8`, the number minus one) wears the new one in his own colour (`+0x1B94`), and his original piece is not drawn. Hairstyles without a file stay the game's and a bald player (−1) stays bald. `MLBPP_HEAD_EXTRA_PJ7M=<file>` gives one to everybody. Checked in the automatic match (22 Dec 2026, 21 replacements, 60 s): 59.8 fps, p95 17.1 ms.
