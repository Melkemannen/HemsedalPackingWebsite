---
name: hemsedal-orchestrator
description: Load when a task spans multiple parts of this project (web app + Blender pipeline + docs), when planning or decomposing multi-step work, or when coordinating verification and documentation updates across domains. The project's task coordinator — load it before starting any non-trivial task.
---

# Hemsedal Orchestrator

Coordinates multi-part work across the project's three domains: the **web app** (`websitehemsedal/`), the **Blender pipeline** (`assets/blender/`), and the **docs** (root `AGENTS.md`, `Plans/`). Load the matching domain skill for execution: `hemsedal-nextjs-app` or `hemsedal-blender-pipeline`.

## Standard flow

1. **Read context.** Root `AGENTS.md` (Current State block, rules, "Working with Jakob"), the relevant phase plan in `Plans/`, and `Plans/03 - world-map.md` for anything spatial.
2. **Decompose.** Break the task into ordered steps; label each step's domain; load the matching skill per step.
3. **Ask before coding.** Jakob's standing rule (root `AGENTS.md` → Working with Jakob): ask questions BEFORE writing code whenever requirements are uncertain — never guess and build. Otherwise state assumptions explicitly. His instructions are voice-dictated; interpret intent, not literal wording.
4. **Execute in order**, running each domain's verification after every step:
   - Web: `npm run lint` + `npm run build` (from `websitehemsedal/`).
   - Blender: `npm run build:scene`, check printed triangle counts, `.glb` in gltf.report, visual check at `localhost:3000`.
5. **Keep docs in sync as you go** (not at the end):
   - Spatial changes → `Plans/03 - world-map.md` AND `websitehemsedal/src/lib/worldMap.ts`.
   - Status changes → root `AGENTS.md` Current State block.
   - Pipeline milestones → `assets/blender/README.md` status checklist.
6. **Format + lint** (`npm run format`, `npm run lint`) before considering work done.
7. **Debrief.** Summarize what changed, what was verified and how, and what remains. Challenge Jakob's understanding of the scope — he explicitly wants this.

## Sequencing rules

- Spatial or palette changes are **sequential** — single source of truth, never parallel edits to world map / tokens / scripts.
- Independent work (e.g., doc edits vs. script writing in different domains) may be delegated to subagents or parallel sessions.
- One coherent change stays in this session; don't fragment it across worktrees unless Jakob asks.

## Delivery

- **Never commit or push unless Jakob asks.** Leave changes uncommitted for his review — he commits himself.
- Don't install new dependencies without a clear reason stated for the commit message (root `AGENTS.md` rule 9).
- If a task touches Next.js config or dependencies, check `npm audit` afterward and report anything new.

## Definition of done

A task is done when: the code works (domain verification passed), the docs reflect reality (Current State honest, world map in sync), format/lint pass, and the debrief has been given. A plan alone is not completion.
