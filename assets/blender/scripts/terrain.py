"""Stage: terrain (milestone 1) — heightfield landscape + frozen lake ice.

Self-contained: builds everything from code on an empty factory scene.
Height/color functions take WORLD-MAP coordinates (three.js convention:
+X east, +Y up, +Z north); conversion to Blender's Z-up happens at mesh
creation via lib/coordinates.py.

Terrain character (vision brief 2026-12-25, refs: Mountains-jaggedButRolling,
Alpenglow-colourPalate): a V-shaped valley running north–south — narrow flat
floor, steep walls — closed to the north by a broad rolling massif whose
summits alone are jagged. Snow covers everything except steep rock faces,
the pine band below the tree line, and windswept floor patches. Mood "blend":
cool blue shade on low valley snow, warm alpenglow tint on high snow.

World map reference: Plans/03 - world-map.md
  - extents X/Z: -150..+150, height 0..+90
  - valley floor: narrow strip |x| < ~14, Y ~ 2-4
  - north massif z 35..115, Y up to ~85 (rolling base, jagged summits)
  - frozen lake center (-5,-28), surface Y = -0.5 (provisional — pending
    cabin siting, see world map zone 3)
  - east wall x 14..75, Y up to ~45 (ski slope, rolling)
  - west wall x -14..-75, Y up to ~30 (forest, tree line ~Y 16)
  - southern hills z -50..-130, Y up to ~13 (valley opens to the south)

Run directly (debug, no save/export):
  Blender --background --python scripts/terrain.py
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

from lib import palette, scene_utils  # noqa: E402
from lib.coordinates import to_blender  # noqa: E402

# ---------------------------------------------------------------------------
# Tunables — artist controls. Edit these, then re-run `npm run build:scene`.
# ---------------------------------------------------------------------------
SEED = 20251225
GRID_HALF_SIZE = 150.0  # world extents +/-150 (world map)
GRID_SEGMENTS = 200  # 200x200 quads = 80k tris (budget: terrain < 300k)

# Valley cross-section (V-shape): flat floor strip, walls rise beyond this.
VALLEY_HALF_WIDTH = 14.0  # floor half-width; walls start rising at |x| =
WALL_REACH = 75.0  # |x| where east/west walls reach full height
EAST_WALL_HEIGHT = 30.0  # base rise of the east (ski) wall
EAST_WALL_VARIATION = 18.0  # low-frequency variation on top of the base
WEST_WALL_HEIGHT = 20.0  # base rise of the west (forest) wall — gentler
WEST_WALL_VARIATION = 14.0

# North massif — broad rolling forms; jaggedness only near the summits.
MASSIF_START_Z = 35.0  # massif starts rising at this z
MASSIF_FULL_Z = 115.0  # massif reaches full height at this z
MASSIF_HEIGHT = 50.0  # base height of the massif's broad forms
MASSIF_VARIATION = 26.0  # low-frequency variation (rolling summits)
JAG_WINDOW_LO = 55.0  # jaggedness starts blending in at this massif height
JAG_WINDOW_HI = 75.0  # ...and is full strength above this height
JAG_HEIGHT = 20.0  # summit jaggedness amplitude

# Southern hills — gentle backdrop; the valley opens to the south.
SOUTH_START_Z = 50.0  # rises beyond z = -50
SOUTH_FULL_Z = 130.0
SOUTH_HEIGHT = 5.0
SOUTH_VARIATION = 6.0

SMAX_K = 1.2  # smooth-max blend width (world units) between landforms

# Frozen lake — small, on the valley floor (provisional position, world map
# zone 3; final siting happens with the cabin in milestone 2).
LAKE_CENTER = (-5.0, -28.0)  # world (x, z)
LAKE_SURFACE_Y = -0.5  # world map: lake level
LAKE_BED_Y = -0.9  # terrain bed sits just below the ice surface
LAKE_FLAT_RADIUS = 8.0  # fully flat inside this radius
LAKE_SHORE_RADIUS = 14.0  # blends back to surrounding terrain
ICE_RADIUS = 9.5  # ice disk radius (world units)

# Vertex color rules (vision brief: snow-first, warm tops / cool valley).
ROCK_SLOPE = 0.5  # rise/run where rock starts showing through snow
ROCK_BLEND = 0.2  # width of the rock transition band
TREE_LINE = 16.0  # forest band tops out around this height (noisy edge)
TREE_BLEND = 5.0  # width of the tree-line transition band
FOREST_STRENGTH = 0.8  # max pine mix in the forest band
GLOW_BOTTOM = 50.0  # alpenglow tint starts at this height
GLOW_TOP = 85.0  # ...full strength above this height
GLOW_STRENGTH = 0.35  # max warm tint mix on high snow
SHADE_TOP = 10.0  # cool blue shade fades out above this height
SHADE_BLEND = 6.0  # width of the shade transition band
SHADE_STRENGTH = 0.5  # max cool tint mix on low, flat snow
BARE_STRENGTH = 0.3  # windswept grass/valley patches on the floor

NOISE_FREQ = 0.018  # base noise frequency (1/world units)

# ---------------------------------------------------------------------------
# Height field (deterministic — fixed seed, position-based Perlin noise)
# ---------------------------------------------------------------------------
noise.seed_set(SEED)


def _clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def smoothstep(e0, e1, x):
    t = _clamp((x - e0) / (e1 - e0))
    return t * t * (3.0 - 2.0 * t)


def _n(x, z, freq, offset=0.0):
    """Deterministic Perlin noise sample, roughly in [-1, 1]."""
    return noise.noise(Vector((x * freq + offset, z * freq + offset, offset * 0.7)))


def fbm(x, z, freq=NOISE_FREQ, octaves=4, gain=0.5, lacunarity=2.0):
    """Fractal Brownian motion, normalized to roughly [-1, 1]."""
    total, amp, f, norm = 0.0, 1.0, freq, 0.0
    for i in range(octaves):
        total += amp * _n(x, z, f, offset=13.7 * i)
        norm += amp
        amp *= gain
        f *= lacunarity
    return total / norm


def ridged(x, z, freq, octaves=3):
    """Ridged multifractal — sharp crests for jagged summits, roughly [0, 1]."""
    total, amp, f, norm = 0.0, 1.0, freq, 0.0
    for i in range(octaves):
        n = 1.0 - abs(_n(x, z, f, offset=31.1 * i))
        total += amp * n * n
        norm += amp
        amp *= 0.5
        f *= 2.0
    return total / norm


def _smax(fields, k=SMAX_K):
    """Exponential smooth maximum of absolute height fields.

    Blends overlapping landforms (valley walls meeting the massif) without
    stacking their heights; k is the blend width in world units.
    """
    m = max(fields)
    return m + k * math.log(sum(math.exp((f - m) / k) for f in fields))


def _unit_fbm(x, z, freq, octaves=3, offset=0.0):
    """fbm remapped to roughly [0, 1]."""
    return 0.5 + 0.5 * fbm(x, z, freq=freq, octaves=octaves)


def height(x, z):
    """Terrain height at world (x, z). Returns world Y (up axis)."""
    # Valley floor — narrow, gently undulating strip (the landform fields
    # below are absolute heights; the floor is the base everywhere).
    floor = 0.8 + 0.7 * fbm(x, z, freq=0.03, octaves=3)

    # East wall — ski slope: steep rise, rolling character.
    east = floor + smoothstep(VALLEY_HALF_WIDTH, WALL_REACH, x) * (
        EAST_WALL_HEIGHT + EAST_WALL_VARIATION * _unit_fbm(x, z, 0.009)
    )

    # West wall — forest side: gentler rise.
    west = floor + smoothstep(VALLEY_HALF_WIDTH, WALL_REACH, -x) * (
        WEST_WALL_HEIGHT + WEST_WALL_VARIATION * _unit_fbm(x, z, 0.011, offset=4.2)
    )

    # North massif — broad rolling base from low-frequency noise...
    massif_t = smoothstep(MASSIF_START_Z, MASSIF_FULL_Z, z)
    massif = floor + massif_t * (
        MASSIF_HEIGHT + MASSIF_VARIATION * _unit_fbm(x, z, 0.007, offset=8.8)
    )
    # ...plus ridged jaggedness weighted in only near the summits, so lower
    # slopes and ridges stay smooth and rolling (reference: jaggedButRolling).
    jag_w = smoothstep(JAG_WINDOW_LO, JAG_WINDOW_HI, massif)
    if jag_w > 0.0:
        massif += jag_w * JAG_HEIGHT * ridged(x, z, freq=0.02)

    # Southern hills — gentle; the valley opens to the south.
    south = floor + smoothstep(SOUTH_START_Z, SOUTH_FULL_Z, -z) * (
        SOUTH_HEIGHT + SOUTH_VARIATION * _unit_fbm(x, z, 0.02, offset=2.4)
    )

    # Combine landforms without stacking heights where they overlap.
    h = _smax([floor, east, west, massif, south])

    # Frozen lake — flat bed just below the ice surface (world map zone 3).
    dx = x - LAKE_CENTER[0]
    dz = z - LAKE_CENTER[1]
    d = math.sqrt(dx * dx + dz * dz)
    w = 1.0 - smoothstep(LAKE_FLAT_RADIUS, LAKE_SHORE_RADIUS, d)
    if w > 0.0:
        h = h * (1.0 - w) + LAKE_BED_Y * w

    return h


# ---------------------------------------------------------------------------
# Vertex color rules (vision brief 2026-12-25: snow-first; warm tops, cool
# valley, pine band below the tree line, rock on steep faces)
# ---------------------------------------------------------------------------
def vertex_color(x, z, h, s):
    """Palette color for a vertex at world (x, z), height h, slope s."""
    snow = palette.color("snow")
    rock = palette.color("rock")
    pine = palette.color("pine")
    valley = palette.color("valley")
    grass = palette.color("grass")

    # Base: powdery snow everywhere.
    c = snow

    # Cool blue shade on low, flat valley snow (mood "blend": blue valley).
    shade_w = (1.0 - smoothstep(SHADE_TOP - SHADE_BLEND, SHADE_TOP + SHADE_BLEND, h)) * (
        1.0 - smoothstep(0.25, 0.5, s)
    )
    c = palette.mix(c, palette.SNOW_SHADE, shade_w * SHADE_STRENGTH)

    # Warm alpenglow tint on high snow (mood "blend": warm tops).
    glow_w = smoothstep(GLOW_BOTTOM, GLOW_TOP, h)
    c = palette.mix(c, palette.ALPENGLOW, glow_w * GLOW_STRENGTH)

    # Rock on steep faces — outcrops showing through the snow.
    c = palette.mix(
        c, rock, smoothstep(ROCK_SLOPE - ROCK_BLEND, ROCK_SLOPE + ROCK_BLEND, s)
    )

    # Pine forest band below the tree line, on moderate slopes, with a noisy
    # edge and patchy density (real tree instances arrive in props.py, M3).
    h_noisy = h + 3.0 * _n(x, z, 0.05, offset=3.1)
    forest_h = smoothstep(1.5, 4.0, h_noisy) * (
        1.0 - smoothstep(TREE_LINE - TREE_BLEND, TREE_LINE + TREE_BLEND, h_noisy)
    )
    forest_s = 1.0 - smoothstep(0.45, 0.7, s)
    forest_n = 0.55 + 0.45 * (0.5 + 0.5 * _n(x, z, 0.08, offset=9.2))
    c = palette.mix(c, pine, forest_h * forest_s * forest_n * FOREST_STRENGTH)

    # Windswept bare patches on the flat valley floor.
    bare = (
        (1.0 - smoothstep(2.5, 5.0, h))
        * (1.0 - smoothstep(0.15, 0.3, s))
        * max(0.0, _n(x, z, 0.06, offset=5.5))
    )
    c = palette.mix(c, palette.mix(grass, valley, 0.5), bare * BARE_STRENGTH)

    # Lake bed — dark and cold.
    if h < 0.0:
        c = palette.mix(valley, rock, 0.35)

    # Subtle deterministic variation so large areas don't look flat.
    v = 0.94 + 0.12 * (0.5 + 0.5 * _n(x, z, 0.35, offset=7.3))
    return (c[0] * v, c[1] * v, c[2] * v, 1.0)


# ---------------------------------------------------------------------------
# Mesh construction
# ---------------------------------------------------------------------------
def _new_mesh_object(name, verts, faces, collection):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj


def build_terrain(collection):
    n = GRID_SEGMENTS
    half = GRID_HALF_SIZE
    step = 2.0 * half / n
    xs = [-half + i * step for i in range(n + 1)]
    zs = [-half + j * step for j in range(n + 1)]

    # Height grid computed once; slopes derived from grid neighbors.
    H = [[height(x, z) for z in zs] for x in xs]

    def grid_slope(i, j):
        i0, i1 = max(0, i - 1), min(n, i + 1)
        j0, j1 = max(0, j - 1), min(n, j + 1)
        dhx = (H[i1][j] - H[i0][j]) / ((i1 - i0) * step)
        dhz = (H[i][j1] - H[i][j0]) / ((j1 - j0) * step)
        return math.sqrt(dhx * dhx + dhz * dhz)

    verts, faces, colors = [], [], []
    h_min, h_max = float("inf"), float("-inf")
    for i, x in enumerate(xs):
        for j, z in enumerate(zs):
            h = H[i][j]
            h_min, h_max = min(h_min, h), max(h_max, h)
            verts.append(to_blender(x, h, z))
            colors.append(vertex_color(x, z, h, grid_slope(i, j)))

    for i in range(n):
        for j in range(n):
            a = i * (n + 1) + j
            b = a + 1
            c = a + (n + 1)
            d = c + 1
            # Winding chosen so normals point up (+Z in Blender -> +Y in glTF)
            faces.append((a, b, c))
            faces.append((b, d, c))

    obj = _new_mesh_object("terrain_main", verts, faces, collection)
    mesh = obj.data
    attr = scene_utils.set_active_color_attribute(mesh, "Col")
    for idx, col in enumerate(colors):
        attr.data[idx].color = col
    scene_utils.shade_smooth(mesh)
    print(f"terrain_main: {len(verts)} verts, {len(faces)} tris, height {h_min:.1f}..{h_max:.1f}")
    return obj


def build_lake_ice(collection):
    """Flat ice disk at the lake surface (world map zone 3)."""
    segs = 64
    cx, cz = LAKE_CENTER
    verts = [to_blender(cx, LAKE_SURFACE_Y, cz)]
    for k in range(segs):
        a = 2.0 * math.pi * k / segs
        verts.append(
            to_blender(cx + ICE_RADIUS * math.cos(a), LAKE_SURFACE_Y, cz + ICE_RADIUS * math.sin(a))
        )
    # Counter-clockwise seen from above -> normals up
    faces = [(0, 1 + k, 1 + (k + 1) % segs) for k in range(segs)]

    obj = _new_mesh_object("lake_ice", verts, faces, collection)
    mesh = obj.data
    attr = scene_utils.set_active_color_attribute(mesh, "Col")
    base = palette.ICE
    for idx in range(len(verts)):
        v = 0.96 + 0.08 * (idx % 7) / 6.0  # faint deterministic variation
        attr.data[idx].color = (base[0] * v, base[1] * v, base[2] * v, 1.0)
    print(f"lake_ice: {len(verts)} verts, {len(faces)} tris")
    return obj


def build():
    terrain_coll = scene_utils.ensure_collection("Terrain")
    build_terrain(terrain_coll)
    build_lake_ice(terrain_coll)
    # Simple material so meshes export cleanly; World.tsx overrides materials
    # in the browser anyway (vertex colors carry the palette).
    mat = bpy.data.materials.new("vertex_color")
    mat.use_nodes = True
    for obj in terrain_coll.objects:
        obj.data.materials.append(mat)


if __name__ == "__main__":
    # Direct run: build this stage only, print stats — no save, no export.
    scene_utils.reset_scene()
    build()
    scene_utils.print_scene_stats()
