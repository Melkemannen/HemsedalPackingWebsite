# World Map — Hemsedal 3D Landscape

> **This is the single source of truth for all spatial decisions.** Every coordinate, zone boundary, landmark position, and camera angle in the 3D scene is defined here. When you move something in the `bpy` scripts, update this map. When you place something in code, read from this map.

---

## Coordinate System

| Property | Value |
|---|---|
| **Unit** | 1 Blender unit = 1 meter = 1 three.js world unit |
| **Up axis** | +Y in world/three.js/glTF coordinates. Blender is natively Z-up — the glTF exporter converts (world (x, y, z) = Blender (x, −z, y)); always convert via `assets/blender/scripts/lib/coordinates.py` |
| **Origin (0, 0, 0)** | Center of the valley floor — the gathering area |
| **Ground level** | Y = 0 at the valley floor |
| **World extents** | X: −150 to +150, Z: −150 to +150, Y: 0 to +90 |
| **Scale reference** | A cabin is ~4m tall to the ridge. A pine tree is ~8–12m tall. A person would be ~1.7m. A mug is ~9cm. |

### Axis Orientation (top-down view, looking down −Y)

```
                 North (+Z)
                    │
                    │
    West (−X) ──────┼────── East (+X)
                    │
                    │
                 South (−Z)
```

---

## Top-Down Layout (ASCII sketch)

```
                  NORTH MASSIF (+Z: 35 → 115)
              ╔═════════════════════════════════╗
              ║   ▲▲    ▲     ▲▲    ▲    ▲▲     ║  ▲ = jagged summits (Y: 55–85)
              ║  ∿∿∿  ∿∿∿   ∿∿∿  ∿∿∿   ∿∿∿     ║  ∿ = rolling slopes (Y: 15–55)
              ║        ~                         ║  ~ = cairn trail marker
              ╚════════╤═════════════╤═════════╝
                       │             │
    WEST WALL          │   VALLEY    │          EAST WALL (+X: 14 → 75)
    (−X: −14 → −75)    │   FLOOR     │          ski slope, rolling (Y ≤ ~45)
    ~~~ forest         │  (|x| < 14) │          ⛷️ ski lift pylon (55, 15)
    ~~~ tree line Y~16 │             │
    ~~~                │   🧊 lake    │
                       │  (−5, −28)  │
                       │ ☕🏠 cabin  │
                       │   (12, −8)  │
                       │  ○ gathering │
              ╔════════╧═════════════╧═════════╗
              ║     ~~  southern hills  ~~     ║  gentle (Y ≤ ~13)
              ╚════════════════════════════════╝  valley opens to the south
                    SOUTH (−Z: −50 → −130)

    Legend:
    🏠 = Log cabin (hero landmark)
    ☕ = Hot chocolate cup (on the cabin ledge)
    ~  = Stone cairn (trail marker)
    ⛷️  = Ski lift pylon (abandoned)
    🧊 = Frozen lake — small, on the valley floor (Y: −0.5), provisional position
    ▲  = Jagged summit (massif tops only)
    ∿  = Rolling slope
    ~~ = Forest band (below the tree line, Y ≲ 16)
    ○  = Point of interest
```

> **Terrain character (revised 2026-12-25 per `Plans/04 - vision-brief.md`):** V-shaped valley running north–south — narrow flat floor (|x| < ~14), steep walls — closed to the north by a broad rolling massif whose summits alone are jagged (reference: `Mountains-jaggedButRolling.png`). Snow covers everything except steep rock faces, the pine band below the tree line, and windswept floor patches. Mood "blend": cool blue shade on low valley snow, warm alpenglow tint on high snow.

---

## Zones

Each zone is an axis-aligned bounding box in world coordinates `[minX, minZ, maxX, maxZ]`. The center point is `[x, y, z]`.

### Zone 1 — Valley Floor

| Property | Value |
|---|---|
| **Bounds** | `[−14, −50, 14, 35]` |
| **Center** | `[0, 3, −5]` |
| **Elevation** | Y ≈ 2–4 (narrow, gently undulating strip) |
| **Description** | The heart of the scene. The narrow flat floor of a V-shaped valley (axis north–south) where the cabin sits, the trailhead begins, and the group gathers. Steep walls rise on both sides beyond |x| ≈ 14; the valley opens to the south. |
| **Palette** | Snow (`--color-snow`) with cool blue shade (derived `SNOW_SHADE`) and windswept bare patches (grass/valley mix) |
| **Contents** | Cabin, trailhead marker, gathering area, scattered rocks, the frozen lake (zone 3) |
| **Packing category** | Accommodation & indoor gear |

### Zone 2 — North Ridge (Massif)

| Property | Value |
|---|---|
| **Bounds** | `[−80, 35, 80, 120]` |
| **Center** | `[0, 45, 80]` |
| **Elevation** | Y ≈ 15–85 (rolling base, jagged summits) |
| **Description** | A broad massif with rolling snow slopes and jagged rock summits — not spiky noise everywhere (reference: `Mountains-jaggedButRolling.png`). The cairn trail marker sits on a prominent ridge, visible from the valley. Majestic backdrop for hero shots. |
| **Palette** | Snow with warm alpenglow tint (derived `ALPENGLOW`) on high ground, rock (`--color-rock`) on steep faces |
| **Contents** | Stone cairn, rocky outcrops, sparse trees at the base |
| **Packing category** | Navigation & safety (map, compass, first aid) |

### Zone 3 — Frozen Lake

| Property | Value |
|---|---|
| **Bounds** | `[−19, −42, 9, −14]` |
| **Center** | `[-5, -0.5, -28]` |
| **Elevation** | Y ≈ −0.5 (surface), bed −0.9 |
| **Description** | A small frozen lake on the valley floor, south of the cabin — visible from the cabin area (vision brief: "the cabin has a view from the windows of it"). **Provisional position**: final siting happens together with the cabin in milestone 2. Ice disk radius ~9.5, terrain shore blend to radius ~14. The ice is a subtle blue-white, currently a flat `lake_ice` mesh from the Blender pipeline. A runtime water ripple shader plane (`Water.tsx`) is planned but not yet built. |
| **Palette** | Pale ice blue (mix of `--color-snow` and `--color-sky-hor`) |
| **Contents** | Flat ice surface, a few pressure ridges (small ice mounds), shore trees |
| **Packing category** | Outdoor & après-ski (thermos, sunscreen, lip balm) |

### Zone 4 — East Slope

| Property | Value |
|---|---|
| **Bounds** | `[14, −50, 100, 60]` |
| **Center** | `[55, 25, 5]` |
| **Elevation** | Y ≈ 3–45 (steep valley wall) |
| **Description** | The ski slope — the steep east wall of the V-valley, rolling rather than jagged. A half-buried, rusted ski lift pylon marks the abandoned lift line. The terrain here is the most "used" — ski tracks, a small terrain park area. |
| **Palette** | Snow (`--color-snow`) with rock (`--color-rock`) on steep faces, patchy pine below the tree line, rust accents on the pylon |
| **Contents** | Ski lift pylon, ski tracks in snow, a small terrain park jump, lift cable remnants |
| **Packing category** | Ski & snowboard gear (skis, boots, poles, helmet, goggles) |

### Zone 5 — West Slope (Forest)

| Property | Value |
|---|---|
| **Bounds** | `[−100, −50, −14, 40]` |
| **Center** | `[-50, 15, −5]` |
| **Elevation** | Y ≈ 2–30 (forested valley wall, gentler than the east wall) |
| **Description** | Pine forest on the gentler west wall. The tree line sits at roughly Y ≈ 16 (noisy edge, ±5) — below it forest, above it open snow and rock. A narrow trail winds through. |
| **Palette** | Pine band (`--color-pine`, patchy mix with snow), snow above the tree line |
| **Contents** | Pine trees (scattered, ~15–20), a winding trail, a small stream crossing (stone bridge) |
| **Packing category** | Clothing & layers (base layers, mid layers, shell, gloves, hat) |

---

## Landmarks (Hero Elements)

These are the 2–3 hero landmarks — the "authored" elements that give the landscape its identity. Each is placed at an exact world position in Blender.

> **Position note (2026-12-25):** Y values below are probed against the revised terrain so nothing floats or is buried. The cabin was built as a **classic log cabin** (not a stabbur) per Jakob's decision 2026-12-25, together with the hot chocolate cup on its ledge. Final siting of cabin/cairn/pylon still happens in milestone 2 — the cabin's position is provisional pending the lake sightline (vision brief: lake visible from the cabin windows; the lift should sit beside the cabin).

### 🏠 Cabin — Classic Log Cabin

| Property | Value |
|---|---|
| **Position** | `[12, 2.7, -8]` (valley floor, slightly east of center; Y = probed ground) |
| **Rotation** | Y-axis: ~30° (facing the valley opening toward the north ridge; final orientation should also frame the lake to the south) |
| **Scale** | 1.0 (~4m to the ridge, 4m × 5m footprint) |
| **Zone** | Valley Floor |
| **Poly count** | ~2.2k triangles (budget 5–15k) — built 2026-12-25 |
| **Vertex colors** | Dark log brown (`--color-wood`) walls/roof fascia, snow (`--color-snow`) roof + drifts, weathered stone (derived `STONE`) foundation/chimney, amber (`--color-accent`) window panes |
| **Parts** | Stone foundation, crossed-corner log walls (9 courses), gable infill, ridge beam, snow-covered gable roof + snow lumps, stone chimney with snow cap, door with amber handle, 4 windows (2 front, 2 side — panes named `*_glow`), ledge under the front-right window, snow drifts |
| **Glow** | Window panes are emissive via the `*_glow` naming convention (`World.tsx` gives them an emissive amber material); intensity tunable in Leva → "Window Glow" |
| **Story** | "Someone lives here. This is a place." The cabin is the emotional center — warm light in a cold landscape. |
| **Packing category** | Accommodation & indoor gear (sleeping bag, toiletries, indoor shoes, board games) |

### ☕ Hot Chocolate Cup

| Property | Value |
|---|---|
| **Position** | `[14.45, 3.73, -6.36]` (on the cabin ledge, under the front-right window; parented to `cabin_log_cabin`) |
| **Rotation** | Y-axis: ~45° (cabin 30° + cup 15°) |
| **Scale** | 1.0 (real scale: ~9cm tall, ~8cm diameter) |
| **Zone** | Valley Floor |
| **Poly count** | ~0.7k triangles — built 2026-12-25 |
| **Vertex colors** | Brown-beige ceramic (`--color-ceramic`) with worn glaze (lighter rim, dark wear patches), cocoa surface (`--color-cocoa` with lighter crema swirl), near-white steam (derived `STEAM`) |
| **Parts** | Lathe cup body, small torus handle, cocoa surface disk, 3 stylized steam wisps (tapered ribbons) |
| **Story** | "Warmth you can hold." The vision-brief hero shot: hot chocolate by the cabin window, steam rising in front of the glowing window. |
| **Packing category** | Food & drinks (thermos, hot chocolate) |

### 🗿 Cairn — Trail Marker

| Property | Value |
|---|---|
| **Position** | `[-5, 20.8, 65]` (on the north massif's lower slope, visible from the valley; Y = probed ground) |
| **Rotation** | Y-axis: 0° (facing the valley) |
| **Scale** | 1.5 (a cairn is ~1.5m tall, slightly exaggerated for visibility) |
| **Zone** | North Ridge |
| **Poly target** | 1–3k triangles |
| **Vertex colors** | Weathered grey stones (`--color-rock` lightened), patches of snow (`--color-snow`) |
| **Story** | "A marker on the trail. Human presence in the wild." Guides the eye up from the valley to the peaks. |
| **Packing category** | Navigation & safety (map, compass, headlamp, first aid kit, emergency whistle) |

### ⛷️ Ski Lift Pylon

| Property | Value |
|---|---|
| **Position** | `[55, 31.5, 15]` (on the east wall, mid-mountain; Y = probed ground) |
| **Rotation** | Y-axis: ~-15° (slightly tilted, as if abandoned and weather-beaten) |
| **Scale** | 1.0 (a lift pylon is ~8–10m tall) |
| **Zone** | East Slope |
| **Poly target** | 3–8k triangles |
| **Vertex colors** | Rust orange, dark metal grey, bent and weathered |
| **Story** | "The mountain is used. Winter sports history." A relic of the ski area — cables sag, metal rusts, snow half-buries the base. |
| **Packing category** | Ski & snowboard gear (skis/snowboard, boots, bindings, poles, helmet, goggles, ski pass) |

---

## Camera Positions (Hero Shots)

Place these as cameras in Blender's `Cameras` collection. Export their coordinates to `src/lib/cameraPositions.ts`. These become the Phase 2 camera spline waypoints.

### Cam 1 — Valley Overview

| Property | Value |
|---|---|
| **Position** | `[0, 50, 80]` (high on the north massif; Y = probed ground 38.2 + clearance) |
| **Rotation (Euler XYZ)** | `[-0.35, 0, 0]` (looking slightly down toward the valley, south) |
| **Framing** | Wide establishing shot from the massif. The whole valley floor visible below, cabin mid-frame, frozen lake in the middle distance slightly left, southern hills as backdrop. |
| **Mood** | "You are here. This is Hemsedal." |

### Cam 2 — Cabin Foreground

| Property | Value |
|---|---|
| **Position** | `[-15, 4, 12]` |
| **Rotation (Euler XYZ)** | `[-0.1, -0.5, 0]` (looking toward the cabin with peaks behind) |
| **Framing** | Ground-level shot. The cabin fills the lower-right, its warm windows glowing. The north ridge rises behind it. Snow in the foreground. |
| **Mood** | "Warmth in the cold. Someone lives here." |

### Cam 3 — Ridge Overlook

| Property | Value |
|---|---|
| **Position** | `[35, 16, -25]` (on the east wall's lower slope; Y = probed ground 11.4 + clearance) |
| **Rotation (Euler XYZ)** | `[-0.4, 2.5, 0]` (looking back across the valley from the east slope) |
| **Framing** | From the ski slope looking back. The cairn on the north ridge is visible in the distance. The valley floor and cabin are below. The ski pylon is in the mid-ground. |
| **Mood** | "The mountain is vast. You are small. Pack accordingly." |

### Cam 4 — Frozen Lake (optional)

| Property | Value |
|---|---|
| **Position** | `[-5, 4, -42]` (south shore of the valley-floor lake; Y = probed ground 2.7 + eye height) |
| **Rotation (Euler XYZ)** | `[-0.05, 3.14, 0]` (looking north across the ice toward the valley) |
| **Framing** | Low, across the ice from the south shore. The cabin's warm light is a small glow across the valley floor. The north massif towers behind. The ice has subtle blue reflections. |
| **Mood** | "Silence. Cold. Beauty." |

### Cam 5 — Forest Trail (optional)

| Property | Value |
|---|---|
| **Position** | `[-40, 12.5, -10]` (on the west wall inside the forest band, below the tree line; Y = probed ground 10.5 + eye height) |
| **Rotation (Euler XYZ)** | `[-0.05, 0.3, 0]` (looking along the trail toward the valley) |
| **Framing** | Among the pines. The trail winds ahead, dappled light through the trees, snow on the ground. The valley opens up ahead. |
| **Mood** | "The approach. Getting there." |

---

## Packing Checklist → Scene Location Map

The site's purpose is a packing checklist for the Hemsedal trip. Each category of items maps to a location in the 3D scene. In Phase 3, DOM sections will appear as the camera flies to these locations.

| # | Category | Scene Location | Zone | Landmark | Camera Shot |
|---|---|---|---|---|---|
| 1 | **Accommodation & indoor gear** | Cabin interior/exterior | Valley Floor | 🏠 Log Cabin | Cam 2 — Cabin Foreground |
| 2 | **Ski & snowboard gear** | Ski slope, near the lift pylon | East Slope | ⛷️ Ski Lift Pylon | Cam 3 — Ridge Overlook |
| 3 | **Clothing & layers** | Forest trail, among the pines | West Slope | Pine forest | Cam 5 — Forest Trail |
| 4 | **Navigation & safety** | Ridge cairn, the high point | North Ridge | 🗿 Trail Cairn | Cam 3 — Ridge Overlook |
| 5 | **Food & drinks** | Frozen lake, picnic on ice | Frozen Lake | 🧊 Ice surface | Cam 4 — Frozen Lake |
| 6 | **Après-ski & social** | Valley gathering area, near cabin | Valley Floor | 🏠 Cabin (exterior) | Cam 1 — Valley Overview |

---

## Blender Scene Organization

Collections in `assets/blender/hemsedal-landscape.blend`:

```
📁 Terrain
   └── terrain_main                  # The generated landscape mesh

📁 Landmarks
   ├── cabin_log_cabin               # [12, 2.7, -8], rot Y: 30° (empty; 94 part meshes)
   │   └── hot_chocolate_cup         # world [14.45, 3.73, -6.36] (empty; 8 part meshes)
   ├── cairn_trail_marker            # [-5, 20.8, 65], rot Y: 0° (pending)
   └── ski_lift_pylon                # [55, 31.5, 15], rot Y: -15° (pending)

📁 Props
   ├── pine_tree_01 … pine_tree_05   # Scattered in West Slope + valley edges
   ├── rock_01 … rock_08             # Scattered on ridges + valley floor
   ├── bridge_stone                  # Over stream in West Slope
   └── ice_pressure_ridge_01 … 03    # On frozen lake

📁 Cameras (NOT exported)
   ├── cam_overview                  # [0, 50, 80]
   ├── cam_cabin                     # [-15, 4, 12]
   ├── cam_ridge                     # [35, 16, -25]
   ├── cam_lake                      # [-5, 4, -42]
   └── cam_forest                    # [-40, 12.5, -10]

📁 Markers (empties, NOT exported)
   ├── marker_valley_center          # [0, 2.7, 0]
   ├── marker_lake_center            # [-5, -0.5, -28]
   ├── marker_trail_start            # [0, 2.7, 10]
   └── marker_gathering_area         # [5, 2.7, 5]
```

---

## World Bounds (for code)

```typescript
// src/lib/worldMap.ts — WORLD_BOUNDS
export const WORLD_BOUNDS = {
  minX: -150,
  maxX: 150,
  minZ: -150,
  maxZ: 150,
  maxHeight: 90,  // Highest peak Y (terrain currently reaches ~81)
  lakeLevel: -0.5, // Frozen lake surface Y
} as const;
```

---

## Maintenance Rules

1. **When you move a landmark** (in the `bpy` scripts), update its position here AND in `src/lib/worldMap.ts`.
2. **When you add a zone**, update the zone table here AND `worldMap.ts`.
3. **When you add a camera**, update the camera table here AND `src/lib/cameraPositions.ts`.
4. **When you change the palette**, update `src/styles/tokens.css` AND the vertex colors in the `bpy` scripts (`assets/blender/scripts/`), then re-run the pipeline.
5. **This map is the source of truth.** If code and this map disagree, the map wins — fix the code.
