# Vision Brief — Briefing an Agent on the Look

> **Purpose:** This document tells you (Jakob) exactly what to prepare and say so an agent can realize _your_ vision for how the website and terrain should look — precisely, not generically. Work through sections 1–3, fill in the template in section 4, gather the references, and hand everything to the agent. The agent reads this doc, your filled-in brief, and the references, then executes.
>
> **Context for the agent:** current verified state lives in root `AGENTS.md` → Current State. Art-direction decision points (🎨 A–K) are defined in root `AGENTS.md` and `README.md`. Current terrain tunables live at the top of `assets/blender/scripts/terrain.py`.

---

## 1. Gather visual references

Put files in **`assets/references/`** (see its README for naming). Name files so their role is obvious, e.g. `terrain-north-ridge.jpg`, `cabin-stabbur-exterior.jpg`, `mood-blue-hour.jpg`.

| What to gather                   | Why the agent needs it                                                      | Suggested sources                                                                                                                  |
| -------------------------------- | --------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| Photos of **Hemsedal itself**    | Ground truth for terrain shape, scale, snow lines, vegetation               | Your own trip photos, [visithemsedal.com](https://www.visithemsedal.com), Google Maps photos of specific spots, ski-center webcams |
| **Terrain character** references | Peaks vs. rolling hills, jaggedness, how dramatic the relief should feel    | Photos of Norwegian alpine terrain you like — note which _parts_ you like                                                          |
| **Landmark** references          | Stabbur cabin (log construction, grass roof), stone cairns, ski lift pylons | Search "norwegian stabbur cabin", "stone cairn norway", "ski lift pylon rusted"                                                    |
| **Mood/atmosphere** references   | Time of day, fog, light quality, grading feel                               | Winter dusk / blue hour / overcast mountain photos                                                                                 |
| **Website feel** references      | Scroll/camera feel, DOM-over-3D composition, typography                     | basement.studio (already the inspiration) + 1–2 others; say _specifically_ what you like (camera moves, spacing, type)             |

**For every reference, add one line in the brief:** what the agent should take from it (silhouette? color? mood? composition?) and what to ignore. A photo without a note is ambiguous — your standing rule is "leave nothing to ambiguity."

## 2. Describe the terrain precisely

Answer these in the brief (maps to 🎨 B, terrain character):

- **Character:** jagged alpine peaks / rolling fjord hills / wide valley with distant peaks — pick, blend, or point at reference photos
- **Drama scale:** how tall should peaks _feel_ relative to the valley? (Current script peaks reach ~71 world units; the world map says max 60 — say which you want.)
- **Snow:** caps only, or down to mid-slopes? How white vs. blue-white?
- **Valley floor:** flat and open, or undulating? Where does the forest start?
- **The lake:** size, shape, how visible it should be from the valley
- **What you dislike about the current render** — be specific: "peaks too pointy", "valley too dark", "snow line too high", "noise looks repetitive". Specific critique is what makes iteration converge.

## 3. Describe mood, landmarks, and framing

- **Mood (🎨 E/G):** time of day (crisp morning / overcast / blue hour / alpenglow), fog density, warm-vs-cool grading. The phase plan (`Plans/02`) has a mood table — pick one or describe your own with a reference photo.
- **Palette (🎨 A):** current tokens in `websitehemsedal/src/styles/tokens.css`. Say _keep / adjust / replace_, with hex values or a reference photo to sample colors from. Remember: palette changes must mirror Blender vertex colors (rule 6).
- **Landmarks (🎨 C/D):** which of cabin / cairn / ski pylon stay; style (stylized low-poly vs. more detailed); any placement changes vs. the world map.
- **Camera (🎨 F):** the hero shots in `Plans/03 - world-map.md` — which stay, which change, and what each shot should _feel_ like ("warmth in the cold", "the mountain is vast").
- **Website layer (🎨 H/I):** typography and copy voice — these are Phase 3/4 concerns; either describe them now or write "defer" explicitly so the agent doesn't guess.

## 4. Fill-in template — copy this into your brief

```markdown
# My vision brief (Jakob, date: 25.12)

## References (files in assets/references/)

- terrain: Tall mountains → take The feeling of height, and small peaks on the mountainside giving depth ignore overly sharp peaks and repetitive noise patterns
- cabin: Wodden cabins which are cozy → take The log construction and grass roof ignore modern cabins with metal roofs
- cairn / pylon: Cairns are buried in the snow and not visible, pylons marking the trail are hi-vis orange → take the high visibility of the pylons and the subtlety of the cairns ignore pylons that are too tall or bright, and cairns that are too prominent. Pylons should be low-poly and stylized, not realistic, about the height of a person.
- mood: Alpenglow → take The warm, golden light on the mountainside ignore overly saturated or harsh lighting
- website feel: Akin to that of https://basement.studio → I like The camera moving smoothly to fixed places, prebaked scenes with depth-of-field. I also like a human-interactive side, along with a more text oriented side which machines can read easier/sums up the information. ignore The overly busy and distracting animations, and the lack of a clear hierarchy of information.
- Skilift: The ski lift is placed beside a cabin made out of wood. It is metal-grey with 6-seat wide chairs. The bottom of the chairs are roughly 4 persons above the ground. The chair is suspended by a single metal cable pulling it along. It disappears into the distance over a ridge. 

## Terrain

- Character: Fjords with jagged peaks and wide valleys
- Peak height feel (vs. current ~71 / map max 60): The top should feel about 600 meters above the valley floor. The top peaks are jagged, ridges are smoother.
- Snow line and color: White powdery snow down to the lift, a slight yellow from the alpenglow light. 
- Valley floor: V-shaped valley, narrow at the bottom. The forest goes up roughly half the valley walls, with the tree line being roughly 1/3 of the way up the valley walls. The valley floor is mostly flat with a few small hills and rocks.
- Forest / tree line: The forest is mostly pine trees.
- Lake: A small lake is visible in the centre of the valley, visible from the cabin by the lift. The cabin has a view from the windows of it. 
- Current render dislikes (specific): N/A (defer to Phase 4)

## Mood & palette

- Time of day / weather: Alpenglow, scattered atmospheric clouds, light snow falling in the valley
- Snow density: Just enough that you can see the peak
- Grading (warm/cool, contrast, vignette): Warm, high contrast, slight vignette
- Palette: keep / adjust / replace → N/A (defer to Phase 4)

## Landmarks & cameras

- Landmarks (keep/change/style): Cabin by the ski lift, the lift, hot chocolate in the lift, the peak, the lake
- Hero shots (keep/change/feel): 
  - Cabin by the ski lift: Keep, feel cozy and inviting, warm light from the windows
  - Ski lift: Keep, feel adventurous and exciting, with a view of the valley below
  - Peak: Keep, feel majestic and awe-inspiring, with a view of the surrounding mountains
  - Hot chocolate by the cabin window: Keep, feel serene and peaceful, warm steam coming from the cup of chocolate. 

## Website layer

- Typography: defer to Phase 4
- Copy voice: defer to Phase 3

## Priorities

- Must have: Mountains with jagged peaks, cabin by the ski lift, ski lift, hot chocolate by the cabin window, alpenglow lighting
- Nice to have: Snow falling, clouds in the sky, pine trees
- Explicitly NOT wanted: contradictory styling, overly busy animations, modern cabins, pylons that are too tall or bright, cairns that are too prominent
```

## 5. Giving feedback on renders (the iteration loop)

- Open `localhost:3000` yourself (or ask the agent for screenshots) and critique **specific things, not vibes**: "the north ridge should look like reference photo 3, not like the current spiky noise."
- Prioritize every critique: **must-fix** vs. **nice-to-have**.
- Iterate in small loops, one domain at a time: terrain shape → vertex colors → mood (Leva) → landmarks. Re-run `npm run build:scene` between terrain changes.
- Know where the knobs are: geometry/color constants at the top of `assets/blender/scripts/terrain.py`; sky/fog/grading live in the **Leva panel** at runtime; palette in `websitehemsedal/src/styles/tokens.css`.
- When you're happy with a look, tell the agent to **record the decisions** (world map, brief, or AGENTS.md) so the vision survives context resets — like this one.
