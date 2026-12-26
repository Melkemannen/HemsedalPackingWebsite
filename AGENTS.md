# AGENTS.md — Hemsedal Packing Website

> **Purpose:** A scroll-driven, 3D-first winter landscape website for a Hemsedal ski trip packing checklist. Inspired by basement.studio — one persistent 3D scene behind DOM content, camera choreography driven by scroll.

---

## Project Overview

Two goals: (1) learn 3D web development, (2) make sure trip-mates pack properly. The site is a 3D winter landscape of Hemsedal, Norway, with a packing checklist layered on top. The landscape is the brand; the checklist is the utility.

**Current phase:** Phase 1 — Landscape MVP (terrain AI-authored via `bpy` scripts → glTF, first export built 2026-12-25; landmarks/props pending; sky shader + fog + free-fly camera in place).

---

## Current State (verified 2026-12-25, branch `8-actual-scenery-and-such`)

- ✅ Next.js app scaffold, sky shader, fog, free-fly camera, `worldMap.ts`, `cameraPositions.ts` — present and in sync with the world map
- ✅ `assets/blender/README.md` — pipeline doc with all decisions recorded; `npm run build:scene` wired; `terrain.py` (M1) + `landmarks.py` (M2: log cabin + hot chocolate cup) building; cairn/pylon + `props.py` pending (M2/M3)
- ✅ `hemsedal-landscape.blend` + `public/models/hemsedal-landscape.glb` — regenerated 2026-12-25 by `npm run build:scene` after the **vision-brief terrain revision**: V-shaped valley (narrow floor |x|<14, steep walls), broad north massif reaching ~81 with jagged summits only, snow-first vertex colors (cool blue valley shade, warm alpenglow tint on high snow, pine band below tree line Y≈16), lake moved into the valley floor at (−5,−28) — provisional pending cabin siting. **M2 assets added same day**: classic log cabin at [12, 2.7, −8] with emissive windows (`*_glow` naming → `World.tsx` emissive material, Leva "Window Glow" intensity) + hot chocolate cup with steam wisps on the cabin ledge at [14.45, 3.73, −6.36]. 82,992 tris total, 420 KB optimized. Landmark/camera Y values in the world map re-probed against the new terrain.
- 🎨 Vision brief filled in (`Plans/04 - vision-brief.md`) + references in `assets/references/`; decided mood: **blend** — alpenglow-warm tops, cool blue valley, warmth reserved for cabin windows ("lo-fi girl in 3D"). Peak scale: feel, not literal (no world rescale).
- ❌ Color grading shader — planned (Phase 1 plan, step 9), not built
- ✅ Blender 5.3.1 installed at `/Applications/Blender.app` (verified 2026-12-25)

---

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | Next.js 16 (App Router) + TypeScript (strict) + React Compiler |
| 3D | three.js + @react-three/fiber v9 + @react-three/drei v10 |
| Shaders | GLSL (stored as TS template strings in `src/lib/shaders/`) |
| Tuning UI | Leva (dev-only live parameter panel) |
| Scroll / motion | Lenis + GSAP (installed, not yet wired) |
| State | Zustand (installed, not yet used) |
| Styling | CSS custom properties (design tokens) + CSS Modules — **no Tailwind** |
| Lint / format | ESLint (flat config, core-web-vitals + TS) + Prettier |
| Terrain | AI-authored via Blender Python (bpy) scripts, exported as glTF with baked vertex colors |
| Assets | Blender → glTF 2.0 (.glb) → gltf-transform (Draco/KTX2) |

---

## Repository Structure

```
HemsedalPackingWebsite/
├── AGENTS.md                    # This file
├── README.md                    # Project vision + art direction decision points
├── .vibe/
│   └── skills/                    # Project skills: hemsedal-blender-pipeline, hemsedal-nextjs-app, hemsedal-orchestrator
├── assets/
│   ├── blender/
│   │   ├── README.md                 # AI Blender pipeline — the operating manual
│   │   ├── scripts/                  # bpy scripts — SOURCE OF TRUTH for geometry (versioned)
│   │   └── hemsedal-landscape.blend  # Generated output — gitignored, never hand-edit
│   └── references/               # Visual references for the vision brief (Plans/04)
├── Plans/                       # Phase-by-phase implementation plans
│   ├── README.md                # Plan navigation guide
│   ├── 0 - planWebsiteHemsedal.md       # Master plan (architecture, stack, roadmap)
│   ├── 01 - plan-phase-0-setup.md        # Phase 0: scaffold (complete)
│   ├── 02 - plan-phase-1-landscape-mvp.md # Phase 1: Blender-authored landscape (in progress)
│   ├── 03 - world-map.md        # World map — coordinate system, zones, landmark positions
│   └── 04 - vision-brief.md     # Vision brief — how to brief an agent on the look (fill in + references)
└── websitehemsedal/             # The Next.js app
    ├── AGENTS.md                # App-level agent rules (Next.js specifics)
    ├── package.json
    ├── next.config.ts
    ├── tsconfig.json
    ├── .prettierrc
    ├── eslint.config.mjs
    ├── public/
    │   └── models/
    │       └── hemsedal-landscape.glb  # Generated glTF export (git-tracked for deploys)
    └── src/
        ├── app/                 # App Router (layout.tsx, page.tsx, globals.css)
        ├── components/          # React components (World, Scene, Sky, etc.)
        ├── lib/
        │   ├── shaders/         # GLSL shaders (sky only so far — grading planned, no terrain shader)
        │   ├── worldMap.ts      # World coordinates, zones, landmark references
        │   └── cameraPositions.ts # Saved hero camera shots
        └── styles/
            ├── tokens.css       # Design tokens (palette, type, spacing, z-index)
            └── base.css         # CSS reset + base layers
```

---

## Code Conventions

### TypeScript
- Strict mode is on. No `any` without a comment explaining why.
- Use `import type` for type-only imports.
- Path alias: `@/*` → `./src/*`.

### React / R3F
- All 3D components are client components (`"use client"`).
- Shaders live in `src/lib/shaders/*.ts` as exported template strings. Only **sky** shaders exist so far (**grading** is planned, not built) — terrain is a Blender-authored mesh, not a shader.
- The **bpy scripts** (`assets/blender/scripts/`) are the source of truth for all geometry — they generate the `.blend` headlessly. Export → optimize → load via `useGLTF` in `World.tsx`. Full procedure: `assets/blender/README.md`.
- Leva `useControls` is used for tunable visual parameters (sky colors, fog, grading, window glow intensity). Never hardcode a value that should be tunable.
- **Emissive glow convention:** meshes named `*_glow` in the Blender scripts get an emissive amber material in `World.tsx` (accent read from the `--color-accent` CSS token). Use this for cabin windows, lanterns, etc.
- The `<Canvas>` is mounted once in `Scene.tsx`, fixed full-screen behind DOM content (`.canvas-container`).
- DOM content scrolls over the canvas (`.content-layer`).
- **World map:** `Plans/03 - world-map.md` defines all coordinates, zones, and landmark positions. `src/lib/worldMap.ts` mirrors it in code. Always update both when moving something.

### CSS / Design Tokens
- **No Tailwind, no CSS-in-JS.** All styling is CSS custom properties + CSS Modules.
- `src/styles/tokens.css` defines the entire design system: palette, fluid type scale, spacing rhythm, z-index layers, easing curves, breakpoints.
- The palette in `tokens.css` **must mirror** the Blender vertex colors and shader colors. When you change a color in one place, change it in all three.
- Use `clamp()` for fluid values. Use cascade layers (`@layer reset, base, components, utilities`).
- Component-scoped styles go in CSS Modules colocated with the component (e.g., `Hero.module.css`).

### Shaders (GLSL)
- Only **sky** shaders exist so far; **grading** is planned (Phase 1 plan, step 9) but not built. Terrain is a Blender-authored mesh with baked vertex colors — no terrain shader.
- Sky shader: gradient dome + sun glow. Grading shader: exposure, contrast, split-toning, vignette (the "film look").
- All palette colors come from CSS custom properties (read via `getComputedStyle` at init, exposed in Leva).
- When the palette changes in `tokens.css`, update the vertex colors in the `bpy` scripts and re-run the pipeline.

### Prettier
- Config in `websitehemsedal/.prettierrc`: semi-colons, double quotes, 2-space indent, 80 char width, trailing commas (es5).
- Run `npm run format` before committing.

### Git
- Commit messages: short imperative subject, blank line, bullet-point body for multi-line changes.
- Always include the Mistral Vibe co-author trailer:
  ```
  Generated by Mistral Vibe.
  Co-Authored-By: Mistral Vibe <vibe@mistral.ai>
  ```

---

## Development Workflow

### Commands (run inside `websitehemsedal/`)

```bash
npm run dev          # Start dev server (localhost:3000)
npm run build        # Production build (also type-checks)
npm run lint         # ESLint
npm run format       # Prettier write
npm run format:check # Prettier check
```

### The Blender → Browser Loop (Phase 1 heart)

Geometry is AI-authored — the full procedure lives in `assets/blender/README.md`.

1. Write/edit a `bpy` script in `assets/blender/scripts/`
2. `npm run build:scene` (from `websitehemsedal/`) — headless Blender regenerates the `.blend` + raw `.glb`, then gltf-transform optimizes into `public/models/`
3. `npm run dev` → see the result in the browser
4. Tune sky, fog, and grading in the Leva panel
5. **Update `Plans/03 - world-map.md`** if you moved anything
6. Repeat

### Free-Fly Camera (dev only)

| Input | Action |
|---|---|
| Click viewport | Lock pointer (mouse look) |
| `W` `A` `S` `D` | Move horizontally |
| `Space` | Ascend |
| `Shift` | Descend |
| `Esc` | Release pointer lock |

Remove or gate `FreeFlyCamera` behind `NODE_ENV` in Phase 2.

---

## Art Direction Framework (🎨)

The project has 11 explicit art-direction decision points. Each maps to a specific file or Leva panel. **If a parameter is exposed in Leva or a CSS token, it's yours to tune. If it's hardcoded infrastructure, leave it.**

| # | Decision | Where |
|---|---|---|
| 🎨 A | **Palette** (5–7 core colors) | `src/styles/tokens.css` + shader uniforms |
| 🎨 B | **Terrain character** (peaks vs. hills) | `bpy` scripts → `assets/blender/scripts/` |
| 🎨 C | **Landmark concepts** (2–3 hero landmarks) | `bpy` scripts → `assets/blender/scripts/` → `public/models/` |
| 🎨 D | **Landmark placement** (where in the world) | Blender + `Plans/03 - world-map.md` |
| 🎨 E | **Atmosphere mood** (fog, sky, time-of-day) | Leva → "Sky" + scene fog |
| 🎨 F | **Camera framing** (hero shots) | `src/lib/cameraPositions.ts` |
| 🎨 G | **Color grading** (film look) | Leva → "Color Grading" |
| 🎨 H | **Typography** | `src/app/layout.tsx` |
| 🎨 I | **Copy & voice** | `src/app/` content |
| 🎨 J | **Motion personality** (camera easing) | Phase 2 — GSAP timeline |
| 🎨 K | **Postprocessing style** (bloom, grain, DOF) | Phase 4 — postprocessing stack |

### Current Palette (🎨 A — refine freely)

| Token | Value | Role |
|---|---|---|
| `--color-snow` | `#e8edf2` | Snow caps, highlights |
| `--color-rock` | `#3a4250` | Exposed rock, steep faces |
| `--color-grass` | `#2d4a3e` | Alpine ground |
| `--color-pine` | `#1e332a` | Pine forest band, below the tree line |
| `--color-valley` | `#1a2028` | Low areas, valleys |
| `--color-fog` | `#2a3542` | Atmospheric fog |
| `--color-sky-top` | `#1c2836` | Sky zenith |
| `--color-sky-hor` | `#4a6076` | Sky horizon |
| `--color-accent` | `#e8a54b` | Warm amber — cabin lights, UI |
| `--color-wood` | `#4a3428` | Dark log cabin walls, roof fascia, ledge |
| `--color-ceramic` | `#b08d6a` | Hot chocolate cup — brown-beige ceramic |
| `--color-cocoa` | `#683b39` | Hot chocolate surface |

Derived mixes (in `assets/blender/scripts/lib/palette.py`, same pattern as lake ice — not separate tokens): `ALPENGLOW` = snow × accent 0.22 (warm tint on high snow), `SNOW_SHADE` = snow × sky-hor 0.45 (cool blue tint on low valley snow), `ICE` = snow × sky-hor 0.5 (lake ice), `STEAM` = snow × sky-hor 0.12 (cup steam), `CERAMIC_WEAR` = ceramic × snow 0.35 (worn cup rim), `STONE` = rock × snow 0.25 (chimney/foundation).

---

## Key Files Reference

| File | Purpose |
|---|---|
| `Plans/03 - world-map.md` | **World map** — coordinate system, zones, landmark positions, camera shots, packing item locations |
| `assets/blender/README.md` | **AI Blender pipeline** — operating manual for geometry authoring |
| `assets/blender/scripts/` | **bpy scripts** — source of truth for all geometry (versioned) |
| `assets/blender/hemsedal-landscape.blend` | Generated Blender scene — gitignored, do not hand-edit |
| `assets/blender/scripts/terrain.py` | Stage: terrain heightfield + lake ice (M1) |
| `assets/blender/scripts/landmarks.py` | Stage: log cabin + hot chocolate cup (M2, partial — cairn/pylon pending) |
| `websitehemsedal/public/models/hemsedal-landscape.glb` | Optimized glTF export of the Blender scene |
| `websitehemsedal/src/components/Scene.tsx` | Canvas mount, scene composition, Leva panel |
| `websitehemsedal/src/components/World.tsx` | Loads the Blender glTF scene via `useGLTF`; emissive material for `*_glow` meshes (window glow) + Leva "Window Glow" intensity |
| `websitehemsedal/src/components/Sky.tsx` | Gradient sky dome + sun glow shader |
| `websitehemsedal/src/components/FreeFlyCamera.tsx` | Dev-only fly camera (WASD + mouse look) |
| `websitehemsedal/src/lib/shaders/sky.vert.ts` | GLSL: sky dome vertex |
| `websitehemsedal/src/lib/shaders/sky.frag.ts` | GLSL: sky gradient + sun glow |
| `websitehemsedal/src/lib/worldMap.ts` | Code mirror of the world map: zones, landmarks, bounds |
| `websitehemsedal/src/lib/cameraPositions.ts` | Saved hero camera shots (for Phase 2 spline) |
| `websitehemsedal/src/styles/tokens.css` | Design tokens — the brand |
| `websitehemsedal/src/styles/base.css` | CSS reset + base layers + canvas/content z-index |
| `websitehemsedal/src/app/page.tsx` | Home page: mounts Scene + title overlay |
| `websitehemsedal/src/app/layout.tsx` | Root layout, fonts, metadata |

---

## Phase Status

| Phase | Status | Description |
|---|---|---|
| 0 — Setup | ✅ Complete | Next.js + TS + R3F + deps + design tokens + Prettier |
| 1 — Landscape MVP | 🔄 In progress | Blender-authored terrain + landmarks, glTF pipeline, sky shader, fog, free-fly camera, color grading. See `Plans/03 - world-map.md`. |
| 2 — Camera & Scroll | ⬜ Not started | Lenis + GSAP scroll-driven camera spline, nav transitions |
| 3 — Content & CMS | ⬜ Not started | Packing checklist sections, copy, contact form |
| 4 — Art Direction & Polish | ⬜ Not started | Postprocessing, loading screen, fonts, audio |
| 5 — Perf & Launch | ⬜ Not started | Mobile degradation, SEO, analytics, launch |

---

## Working with Jakob

- **Voice-dictated instructions.** Jakob dictates by voice (Voxstral). Expect informal, transcribed phrasing — interpret intent, not literal wording.
- **Leave nothing to ambiguity or randomness** unless explicitly stated. Make reasonable choices and state them, or ask.
- **Ask questions BEFORE writing code** whenever requirements are uncertain — never guess and build.
- **Debrief afterward.** After completing work, walk Jakob through what was done and confirm he understands the scope; he wants to be challenged on it.

---

## Rules for AI Agents

1. **Read before you write.** Always read the target file and its imports before editing.
2. **Read the world map.** `Plans/03 - world-map.md` is the source of truth for all spatial decisions. Check it before placing or moving anything.
3. **Preserve the Next.js agent block** in `websitehemsedal/AGENTS.md` — it's auto-generated and re-added by `next dev`.
4. **Tune via Leva for shaders.** Sky, fog, and grading parameters go through Leva. Never hardcode them.
5. **Geometry is authored by AI via Blender Python.** Terrain, landmarks, and props are generated by AI-written `bpy` scripts executed in Blender (headless: `blender --background --python script.py`), saved to `assets/blender/hemsedal-landscape.blend`. Export → optimize → reload. Never generate geometry in browser code (three.js/R3F) — all geometry originates from the AI-authored Blender scene.
6. **CSS tokens mirror Blender vertex colors and shader colors.** Change all three or none.
7. **Update the world map when you move something.** Both `Plans/03 - world-map.md` (docs) and `src/lib/worldMap.ts` (code).
8. **Run `npm run format` and `npm run lint`** before considering any change done.
9. **Don't install new dependencies** without a clear reason stated in the commit message.
10. **The landscape is the brand.** Every visual decision should make the world feel more like Hemsedal, not more generic.
11. **Phase plans are in `Plans/`.** Read the relevant phase plan before starting work on that phase.
12. **Commit with the Mistral Vibe trailer** (see Git section above).
13. **Load the matching project skill** (`.vibe/skills/`) before domain work: `hemsedal-orchestrator` for multi-part tasks, `hemsedal-blender-pipeline` for geometry, `hemsedal-nextjs-app` for the web app.
