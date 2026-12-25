---
name: hemsedal-nextjs-app
description: Load when working in websitehemsedal/ — Next.js App Router code, React components, the R3F/three.js scene (Scene, World, Sky, FreeFlyCamera), GLSL shaders, CSS tokens and modules, Leva controls, or the dev/build/lint/format commands.
---

# Hemsedal Next.js App

The web app lives in `websitehemsedal/`: Next.js 16.5.3 (App Router) + React 19 + TypeScript strict + React Compiler, with three.js / @react-three/fiber v9 / @react-three/drei v10 for the 3D scene.

## Read first

1. `websitehemsedal/AGENTS.md` — app-level conventions. It contains **two auto-generated Next.js blocks** (`nextjs-agent-rules`, `nextjs-agent-upgrade`) — never remove them; `next dev` re-adds them.
2. Root `AGENTS.md` — project context, palette, rules.
3. For Next.js 16.5.3 API specifics, read the guides in `node_modules/next/dist/docs/` — this version has breaking changes vs older Next.js.

## Hard rules

- **One `<Canvas>`**, mounted once in `Scene.tsx`, fixed full-screen behind DOM content. Never mount a second.
- All 3D components are client components (`"use client"`).
- **Geometry comes from the Blender glTF** via `useGLTF` in `World.tsx` — never generate geometry in browser code. For any geometry work, load the `hemsedal-blender-pipeline` skill instead.
- Shaders are GLSL **TS template strings** in `src/lib/shaders/` (sky only so far; grading planned). All tunable parameters go through **Leva** `useControls` — never hardcode a value that should be tunable.
- Styling: CSS custom properties (`src/styles/tokens.css`) + CSS Modules only. **No Tailwind, no CSS-in-JS.**
- React Compiler is enabled — don't fight it, let it optimize.

## Conventions

- Path alias `@/*` → `./src/*`; `import type` for type-only imports; strict TS, no `any` without a comment.
- Server Components by default; add `"use client"` only when needed (hooks, browser APIs, R3F).
- Palette colors are read from CSS custom properties via `getComputedStyle` at init. Palette changes must mirror Blender vertex colors — see the `hemsedal-blender-pipeline` skill (change all three or none).
- `dpr` clamped to `[1, 2]`. DOM content scrolls over the canvas via `.content-layer`.

## Commands (from `websitehemsedal/`)

```bash
npm run dev          # localhost:3000
npm run build        # production build + type check
npm run lint         # ESLint
npm run format       # Prettier write (run before committing)
npm run build:scene  # regenerate the Blender scene + optimized .glb
```

## Verify before done

`npm run lint` and `npm run build` both pass; `npm run format` run. For visual changes, check `localhost:3000` in the browser.
