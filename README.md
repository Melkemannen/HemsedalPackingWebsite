# HemsedalPackingWebsite
Let's see if this gets done in time



This project is has a twofold purpose:
1. I, being a hungry nerd, want to try to learn 3d web development. I found it cool 2 years ago and i still do. 
2. Me and my collagues are heading to Hemsedal this winter, and i want to make sure that everyone brings the things they need. From experience, people going on an organised trip tend to act a bit like chickens at times, which i don´t particularly enjoy.  

It is heavily inspired by basement.studios, make sure to check them out for how to do it properly!

---

## Running the Project

### Prerequisites

- **Node.js >= 20.9** (Next.js 16 requirement; developed on v24) and npm
- **Blender 5.3.1** at `/Applications/Blender.app` — only needed to *regenerate* the 3D scene, not to run the site. Free, from [blender.org/download](https://www.blender.org/download/). It is not on PATH; the npm script uses the full path.

### Quickstart

```bash
cd websitehemsedal
npm install
npm run dev        # → http://localhost:3000
```

The optimized 3D landscape (`.glb`) is committed, so the site runs without Blender.

### Commands (from `websitehemsedal/`)

| Command | What it does |
|---|---|
| `npm run dev` | Dev server at `localhost:3000` |
| `npm run build` | Production build + type check |
| `npm run lint` | ESLint |
| `npm run format` | Prettier write — run before committing |
| `npm run build:scene` | Regenerate the 3D landscape: headless Blender → raw `.glb` → Draco-optimized into `public/models/` (requires Blender) |

### Exploring the scene (dev)

- **Leva panel** (top-right): live tuning of sky colors, fog, and grading
- **Free-fly camera**: click the viewport to lock the pointer, then `W` `A` `S` `D` to move, `Space` to ascend, `Shift` to descend, `Esc` to release

### Docs map

- [`AGENTS.md`](AGENTS.md) — project conventions, rules for agents, verified current state
- [`Plans/`](Plans/) — phase-by-phase plans + the world map (all 3D coordinates)
- [`assets/blender/README.md`](assets/blender/README.md) — the AI Blender pipeline manual
- [`.vibe/skills/`](.vibe/skills/) — project skills for coding agents

---

## Where to Apply Your Artistic Flair

The code is the canvas — you are the painter. These are the moments where you stop engineering and start art-directing. Each one maps to a specific step in the phase plans.

| # | Decision | What You Choose | Where | Phase |
|---|----------|-----------------|-------|-------|
| 🎨 **A** | **Palette** | 5–7 core colors that define the world (snow, rock, grass, sky, fog, accent). These become CSS tokens and shader uniforms. | `websitehemsedal/src/styles/tokens.css` | 1 |
| 🎨 **B** | **Terrain character** | How dramatic are the mountains? Jagged peaks, rolling hills, wide valleys? Defined in the AI-authored `bpy` scripts. | `assets/blender/scripts/` → `.blend` | 1 |
| 🎨 **C** | **Landmark concepts** | What are the 2–3 hero landmarks? A cabin, a stone cairn, a ski lift pylon? Described to the AI, then generated via `bpy` scripts. | `assets/blender/scripts/` → `public/models/` | 1 |
| 🎨 **D** | **Landmark placement** | Where does each landmark sit? On a ridge, in a valley, beside a trail? Composed via the `bpy` scripts, documented in the world map. | `assets/blender/scripts/` + `Plans/03 - world-map.md` | 1 |
| 🎨 **E** | **Atmosphere mood** | Fog density, sky gradient, time-of-day feel. Crisp morning, moody dusk, blue hour? | Leva → "Sky" + scene fog | 1 |
| 🎨 **F** | **Camera framing** | Where does the camera rest? What are the hero shots that frame the landscape beautifully? | `websitehemsedal/src/lib/cameraPositions.ts` | 1 |
| 🎨 **G** | **Color grading** | The "film look" — warm highlights, cool shadows, contrast, vignette. Subtle or bold. | Leva → "Color Grading" | 1 |
| 🎨 **H** | **Typography** | Display font, body font. Geist is the default — replace with something that has more character. | `websitehemsedal/src/app/layout.tsx` | 4 |
| 🎨 **I** | **Copy & voice** | What does the site say? Playful, practical, poetic? The packing checklist needs a tone. | `websitehemsedal/src/app/` content | 3 |
| 🎨 **J** | **Motion personality** | How does the camera move? Smooth and cinematic, snappy and playful? Easing curves define the feel. | Phase 2 — GSAP timeline tuning | 2 |
| 🎨 **K** | **Postprocessing style** | Bloom intensity, grain amount, depth-of-field strength. The difference between "film" and "WebGL demo." | Phase 4 — postprocessing stack | 4 |

> **Rule of thumb:** If a parameter is exposed in the Leva panel or a CSS token, it's yours to tune. If it's baked into the Blender scene, change it in the `bpy` scripts and re-run the pipeline. The Blender scene is the canvas — `Plans/03 - world-map.md` is the map. The tuning loops are where the magic happens — budget time for them.