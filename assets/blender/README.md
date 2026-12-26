# AI Blender Pipeline — Hemsedal Landscape

> Geometry in this project is **authored by AI via Blender Python (`bpy`) scripts** — never hand-sculpted in the GUI, never generated in browser code. This document is the operating manual. Root `AGENTS.md` rule 5 mandates it.

**Self-contained scripts.** Every script builds its geometry from code, starting from **factory settings** — no script ever reads a previous `.blend`. If something is wrong, fix the script and re-run; there is never anything to delete by hand. Runs are deterministic: fixed random seeds, no unseeded randomness.

## Decisions (2026-12-25)

| #   | Decision             | Choice                                                                                                                                                         |
| --- | -------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Script organization  | **Stages + shared lib** — stage scripts (`terrain.py`, `landmarks.py`, `props.py`) share `scripts/lib/`; `build_all.py` runs all stages in one Blender session |
| 2   | Regeneration command | **One npm script** — `npm run build:scene` (Blender headless + gltf-transform optimize)                                                                        |
| 3   | First milestone      | **Terrain only, end-to-end** — prove script → .glb → browser before adding landmarks/props                                                                     |
| 4   | Terrain heights      | **World map + procedural noise** for now; a fuller world-map design doc is planned                                                                             |
| 5   | Vertex colors        | **Rules in script** — height + slope thresholds pick palette colors                                                                                            |
| 6   | Landmarks            | **Primitives in script** — stylized low-poly from cubes/cylinders/cones                                                                                        |
| 7   | Files                | Raw .glb in `assets/blender/export/` (gitignored); optimized .glb in `public/models/` **committed** for deploys                                                |
| 8   | Terrain character    | **Vision brief 2026-12-25** (`Plans/04`) — V-shaped valley (narrow floor, steep walls), broad rolling massif with jagged summits only, snow-first vertex colors (warm tops / cool valley), lake on the valley floor (provisional) |
| 9   | Asset style & glow   | **Classic log cabin** (not stabbur) + hot chocolate cup, decided 2026-12-25; emissive windows via **`*_glow` mesh naming** → `World.tsx` gives those meshes an emissive amber material (accent from the CSS token), intensity tunable in Leva ("Window Glow") |

## Source of truth

- **`scripts/`** — versioned `bpy` scripts + shared `lib/`. Source of truth for all geometry. Git-tracked, reviewed in diffs.
- **`hemsedal-landscape.blend`** — generated output. **Gitignored. Do not hand-edit.** Regenerate by re-running the scripts.
- **`assets/blender/export/`** — raw glTF exports. Gitignored.
- **`websitehemsedal/public/models/hemsedal-landscape.glb`** — optimized export. **Git-tracked** so deploys (Vercel) work without Blender.

## Prerequisites

- Blender **5.3.1 verified installed** at `/Applications/Blender.app` (checked 2026-12-25) — free, from [blender.org/download](https://www.blender.org/download/)
- On macOS, `blender` is **not on PATH**. Use the full path everywhere (the npm script already does).

## Inputs — read all of these before writing any script

Project docs (the leading guidance for generation — pull these in):

- Root `AGENTS.md` — palette hex values, rules, art-direction decision points
- `Plans/03 - world-map.md` — **all coordinates**, zones, elevations, collections, naming, camera shots
- `Plans/02 - plan-phase-1-landscape-mvp.md` — poly budgets, export/verification criteria (manual-GUI steps superseded)
- `websitehemsedal/src/styles/tokens.css` — the palette as code
- `websitehemsedal/src/lib/worldMap.ts` — code mirror of the coordinates

External references:

- Blender Python API: https://docs.blender.org/api/current/
- glTF 2.0 exporter manual: https://docs.blender.org/manual/en/latest/addons/import_export/scene_gltf2.html

## Repository layout

```
assets/blender/
├── README.md                  # This file
├── scripts/
│   ├── build_all.py           # Entry point — runs all stages in one session
│   ├── lib/                   # Shared modules (paths, palette, scene utils, export)
│   ├── terrain.py             # Stage: terrain (milestone 1)
│   ├── landmarks.py           # Stage: cabin, cairn, pylon (milestone 2)
│   └── props.py               # Stage: trees, rocks, bridge (milestone 3)
├── export/                    # Raw .glb output — gitignored
└── hemsedal-landscape.blend   # Generated — gitignored

websitehemsedal/public/models/
└── hemsedal-landscape.glb     # Optimized export — committed
```

## Workflow

**One command** (from `websitehemsedal/`):

```bash
npm run build:scene
```

This runs `build_all.py` headless (factory reset → all stages → save `.blend` → export raw `.glb`) and then optimizes the raw `.glb` into `public/models/hemsedal-landscape.glb` with Draco compression (decompression is handled automatically by drei's `useGLTF`; no textures are used — vertex colors only — so KTX2 is skipped).

Manual equivalent:

```bash
/Applications/Blender.app/Contents/MacOS/Blender --background --python ../assets/blender/scripts/build_all.py
npx gltf-transform optimize ../assets/blender/export/hemsedal-landscape.raw.glb public/models/hemsedal-landscape.glb \
  --compress draco --join false --simplify false --flatten false \
  --palette false --instance false --texture-compress false
```

The flags matter: `join`/`flatten`/`palette`/`instance` would merge meshes and dissolve the hierarchy, destroying the mesh names the world map depends on, and `simplify` would alter the art-directed geometry. Draco compression alone takes the raw export from ~1.8 MB to ~340 KB.

Then verify the `.glb` in [gltf.report](https://gltf.report) and check `npm run dev`. If anything moved: update `Plans/03 - world-map.md` **and** `src/lib/worldMap.ts`.

**Running a single stage** (debugging): `/Applications/Blender.app/Contents/MacOS/Blender --background --python scripts/terrain.py` builds only that stage from factory settings and prints stats — it does **not** save or export; only `build_all.py` produces files.

## Stage contract

Each stage module (`terrain.py`, `landmarks.py`, `props.py`) exposes a `build()` function:

- `build()` adds its objects to the **current** scene — via `build_all.py` the scene already contains earlier stages; run directly, it starts from an empty factory scene.
- All geometry is created from code — never loaded from a `.blend`.
- Constants an artist would tune (heights, thresholds, colors, seeds) live at the **top of the stage file**.
- `build()` ends by printing triangle counts per mesh (helpers in `lib/scene_utils.py`).

## Script conventions

- **Coordinates:** 1 Blender unit = 1 meter = 1 three.js unit. World-map coordinates use the three.js convention (+Y up, +Z north); Blender is natively Z-up and the glTF exporter converts — **always convert via `lib/coordinates.py` (`to_blender`/`to_world`), never hand-translate**. All positions come from `Plans/03 - world-map.md` — read it before placing anything.
- **Palette:** vertex colors must match `src/styles/tokens.css` exactly (hex values in root `AGENTS.md`). `lib/palette.py` holds the hex values and the sRGB→linear conversion (glTF `COLOR_0` is linear).
- **Collections:** `Terrain`, `Landmarks`, `Props`, `Cameras` (not exported), `Markers` (empties, not exported) — see the world map's "Blender Scene Organization".
- **Naming:** `terrain_main`, `cabin_stabbur`, `cairn_trail_marker`, `ski_lift_pylon`, `pine_tree_01…`, `rock_01…` — object names carry through to glTF.
- **Poly budgets:** terrain < 300k tris, each landmark < 15k, whole scene < 500k.
- **Export settings** (verified against Blender 5.3.1's exporter, 2026-12-25):
  ```python
  bpy.ops.export_scene.gltf(
      filepath="//hemsedal-landscape.raw.glb",
      export_format="GLB",
      export_yup=True,
      export_apply=True,            # apply modifiers
      export_cameras=False,
      export_lights=False,
      export_vertex_color="ACTIVE", # vertex colors carry the palette
  )
  ```
  To list all exporter options for the installed version:
  ```bash
  /Applications/Blender.app/Contents/MacOS/Blender --background --python-expr \
    "import bpy; print(list(bpy.ops.export_scene.gltf.get_rna_type().properties.keys()))"
  ```
- **Determinism:** fixed seeds for all noise and random placement.
- **Verification:** every run prints triangle counts per mesh and total object count. Errors fail the run — no silent warnings.

## Milestones

- [ ] **M1 — Terrain end-to-end**: `terrain.py` → `npm run build:scene` → landscape visible at `localhost:3000` (built 2026-12-25, revised same day per vision brief decision 8 — visual check pending)
- [ ] **M2 — Landmarks**: cabin ✅ (classic log cabin) + ☕ hot chocolate cup ✅ (2026-12-25, 2,928 tris, emissive `*_glow` windows, steam wisps); cairn + ski pylon pending
- [ ] **M3 — Props**: trees, rocks, bridge, ice ridges (fixed-seed scatter)
- [ ] **M4 — Cameras & markers**: placed in the `.blend`, coordinates mirrored to `cameraPositions.ts` / `worldMap.ts`

## Open questions

- Reference material: visual references now live in `assets/references/` (annotated in `Plans/04 - vision-brief.md`); more Hemsedal ground-truth photos welcome.
- Lake position (−5,−28) and cabin siting are provisional — final placement together in milestone 2, keeping the lake visible from the cabin windows (vision brief).
- Resolved 2026-12-25: peak-scale question (script reached ~71 vs map max 60) — decision: "feel, not literal." Massif now reaches ~81, world map max height updated to 90; no world rescale.

## Status

- [x] Blender 5.3.1 installed at `/Applications/Blender.app` (verified 2026-12-25)
- [x] Pipeline decisions recorded (above)
- [x] `npm run build:scene` wired in `websitehemsedal/package.json`
- [x] `scripts/lib/` + `build_all.py` written
- [x] `terrain.py` (M1) — builds clean: 80k-tri terrain + lake ice, vertex colors, Y-up conversion verified
- [x] First optimized `.glb` built (340 KB) and served at `localhost:3000` — visual review pending
- [x] Terrain revised per vision brief (decision 8): V-valley height field (smooth-max landform blend), massif ~81 max with summit-only jaggedness, snow-first vertex colors + `pine` token + derived `ALPENGLOW`/`SNOW_SHADE` tints, lake moved to (−5,−28). `build:scene` clean: 80,064 tris, 329 KB optimized. World map + `worldMap.ts` + `cameraPositions.ts` synced; landmark/camera Y values re-probed.
- [x] `landmarks.py` (M2 partial, decision 9): classic log cabin (foundation, crossed-corner log walls, snow gable roof, stone chimney, 4 emissive `*_glow` windows, door, ledge, drifts) + hot chocolate cup (lathe body, torus handle, cocoa surface, 3 steam wisps) on the cabin ledge. Cup world pos [14.45, 3.73, −6.36]. New tokens: `wood`, `ceramic`, `cocoa` (+ derived `STEAM`/`CERAMIC_WEAR`/`STONE`). `World.tsx`: emissive `*_glow` materials + Leva "Window Glow". Build clean: 2,928 tris; scene total 82,992 tris, 420 KB optimized. glb hierarchy verified (node names, transforms, COLOR_0 on all 79 meshes).
