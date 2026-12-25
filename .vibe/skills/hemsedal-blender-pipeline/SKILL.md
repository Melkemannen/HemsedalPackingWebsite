---
name: hemsedal-blender-pipeline
description: Load when writing, running, or debugging the AI-authored Blender bpy scripts that generate the Hemsedal 3D landscape (assets/blender/scripts/) — terrain, landmarks, props, vertex colors, cameras — or when working on the glTF export/optimize pipeline (npm run build:scene). Any geometry question belongs here.
---

# Hemsedal Blender Pipeline

Geometry in this project is **authored by AI via bpy scripts** — never hand-sculpted in the Blender GUI, never generated in browser code (root `AGENTS.md` rule 5).

## Read first

1. `assets/blender/README.md` — the operating manual: decisions, stage contract, conventions, milestones, status.
2. `Plans/03 - world-map.md` — **all coordinates**, zones, elevations, collections, naming. Read before placing anything.
3. `websitehemsedal/src/styles/tokens.css` — the palette vertex colors must match.

## Hard rules

- Scripts are **self-contained**: every run starts from factory settings and builds geometry from code. Never read a previous `.blend`. If something is wrong, fix the script and re-run — nothing is ever deleted by hand.
- **Deterministic**: fixed seeds for all noise/randomness (`SEED` constant in `terrain.py`).
- `.blend` and `assets/blender/export/` are gitignored generated output. The scripts are the source of truth.
- Blender 5.3.1 lives at `/Applications/Blender.app` — not on PATH. Use the full path or `npm run build:scene`.

## Coordinates — the classic gotcha

The world map uses three.js convention (+Y up, +Z north). **Blender is natively Z-up**; the glTF exporter converts. Mapping: world (x, y, z) = Blender (x, −z, y). **Always convert via `assets/blender/scripts/lib/coordinates.py` (`to_blender` / `to_world`) — never hand-translate coordinates.**

## Workflow

1. Edit a stage script (`terrain.py`, `landmarks.py`, `props.py`) — tunables (heights, thresholds, colors, seeds) live at the **top of the file**.
2. Run `npm run build:scene` from `websitehemsedal/` — headless Blender regenerates the `.blend` + raw `.glb`, then gltf-transform optimizes into `public/models/`.
3. Verify: triangle counts printed per mesh (errors fail the run), `.glb` in [gltf.report](https://gltf.report), then `npm run dev` and look at `localhost:3000`.
4. Single-stage debug: `/Applications/Blender.app/Contents/MacOS/Blender --background --python scripts/<stage>.py` — builds only that stage, prints stats, does **not** save or export.

## Stage contract

Each stage module exposes `build()`: adds objects to the current scene, creates all geometry from code, ends by printing triangle counts. `build_all.py` runs all existing stages in one session; shared helpers live in `scripts/lib/` (`paths`, `palette`, `coordinates`, `scene_utils`, `export_utils`).

## Palette sync (AGENTS.md rule 6)

Vertex colors must match `tokens.css` exactly. Use `lib/palette.py` — it holds the hex values and the sRGB→linear conversion (glTF `COLOR_0` is linear). When the palette changes: update `tokens.css` **and** the scripts, then re-run the pipeline. Change all three or none.

## Don'ts

- Don't remove the `--join false --simplify false --flatten false --palette false --instance false` flags from `build:scene` — they preserve mesh names and hierarchy that the world map depends on (defaults would merge everything into one blob).
- Don't hand-edit the `.blend` or commit it.
- Don't generate geometry in browser code (three.js/R3F).
- Don't move a landmark without updating `Plans/03 - world-map.md` **and** `websitehemsedal/src/lib/worldMap.ts`.

## Poly budgets

Terrain < 300k tris, each landmark < 15k, whole scene < 500k. Optimized `.glb` should stay well under 10 MB.
