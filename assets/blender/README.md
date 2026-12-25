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

- [ ] **M1 — Terrain end-to-end**: `terrain.py` → `npm run build:scene` → landscape visible at `localhost:3000` (built 2026-12-25 — visual check pending)
- [ ] **M2 — Landmarks**: cabin, cairn, ski pylon (primitives, world-map positions)
- [ ] **M3 — Props**: trees, rocks, bridge, ice ridges (fixed-seed scatter)
- [ ] **M4 — Cameras & markers**: placed in the `.blend`, coordinates mirrored to `cameraPositions.ts` / `worldMap.ts`

## Open questions

- Reference material: photos of Hemsedal / stabbur cabins will be added together with the world-map design doc (soon, not this session).
- A fuller world-map design doc is planned — terrain heights may be revised against it.
- Tuning note (2026-12-25): terrain peaks currently reach ~71 world units; the world map says max 60. Adjust the ridge amplitude constants and `SNOW_LINE` at the top of `terrain.py` after visual review.

## Status

- [x] Blender 5.3.1 installed at `/Applications/Blender.app` (verified 2026-12-25)
- [x] Pipeline decisions recorded (above)
- [x] `npm run build:scene` wired in `websitehemsedal/package.json`
- [x] `scripts/lib/` + `build_all.py` written
- [x] `terrain.py` (M1) — builds clean: 80k-tri terrain + lake ice, vertex colors, Y-up conversion verified
- [x] First optimized `.glb` built (340 KB) and served at `localhost:3000` — visual review pending
