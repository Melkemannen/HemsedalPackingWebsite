"""Stage: terrain (milestone 1) — heightfield landscape + frozen lake ice.

Self-contained: builds everything from code on an empty factory scene.
Height/color functions take WORLD-MAP coordinates (three.js convention:
+X east, +Y up, +Z north); conversion to Blender's Z-up happens at mesh
creation via lib/coordinates.py.

World map reference: Plans/03 - world-map.md
  - extents X/Z: -150..+150, height 0..+60
  - valley floor [-40,-40,40,40], Y ~ 0-5
  - north ridge [-60,40,60,120], Y ~ 20-55 (jagged peaks, snow caps)
  - frozen lake [-80,-80,-20,-20], surface Y = -0.5, center (-50,-50)
  - east slope [40,-20,100,60], Y ~ 5-35 (ski slope)
  - west slope [-100,-40,-40,40], Y ~ 2-20 (forest)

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

SNOW_LINE = 26.0  # height where snow starts blending in
SNOW_BLEND = 8.0  # width of the snow transition band
ROCK_SLOPE = 0.55  # rise/run where rock starts showing on steep faces
ROCK_BLEND = 0.25  # width of the rock transition band
VALLEY_TOP = 5.0  # height where valley color finishes blending to grass

LAKE_CENTER = (-50.0, -50.0)  # world (x, z)
LAKE_SURFACE_Y = -0.5  # world map: lake level
LAKE_BED_Y = -0.9  # terrain bed sits just below the ice surface
LAKE_FLAT_RADIUS = 24.0  # fully flat inside this radius
LAKE_SHORE_RADIUS = 36.0  # blends back to surrounding terrain
ICE_RADIUS = 27.0  # ice disk radius (world units)

NOISE_FREQ = 0.018  # base noise frequency (1/world units)
RIDGE_FREQ = 0.012  # ridged noise frequency for the north ridge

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


def ridged(x, z, freq=RIDGE_FREQ, octaves=4):
    """Ridged multifractal — sharp crests for jagged peaks, roughly [0, 1]."""
    total, amp, f, norm = 0.0, 1.0, freq, 0.0
    for i in range(octaves):
        n = 1.0 - abs(_n(x, z, f, offset=31.1 * i))
        total += amp * n * n
        norm += amp
        amp *= 0.5
        f *= 2.0
    return total / norm


def height(x, z):
    """Terrain height at world (x, z). Returns world Y (up axis)."""
    # Valley floor — gently undulating, ~0-5 (world map)
    h = 1.8 + 1.6 * fbm(x, z, freq=0.025, octaves=3)

    # North ridge — rises from z=40, jagged peaks up to ~55 (world map)
    t = smoothstep(40.0, 105.0, z)
    if t > 0.0:
        h += t * (18.0 + 34.0 * ridged(x, z))

    # East slope — ski slope rising toward ~35 at x=100 (world map)
    t = smoothstep(40.0, 95.0, x)
    if t > 0.0:
        h += t * (14.0 + 16.0 * (0.5 + 0.5 * fbm(x, z, freq=0.02)))

    # West slope — forested hill rising toward ~20 at x=-100 (world map)
    t = smoothstep(40.0, 95.0, -x)
    if t > 0.0:
        h += t * (8.0 + 10.0 * (0.5 + 0.5 * fbm(x, z, freq=0.022)))

    # Southern hills — gentle backdrop beyond z=-40
    t = smoothstep(45.0, 130.0, -z)
    if t > 0.0:
        h += t * (5.0 + 7.0 * (0.5 + 0.5 * fbm(x, z, freq=0.02)))

    # Frozen lake — flat bed just below the ice surface (world map)
    dx = x - LAKE_CENTER[0]
    dz = z - LAKE_CENTER[1]
    d = math.sqrt(dx * dx + dz * dz)
    w = 1.0 - smoothstep(LAKE_FLAT_RADIUS, LAKE_SHORE_RADIUS, d)
    if w > 0.0:
        h = h * (1.0 - w) + LAKE_BED_Y * w

    return h


# ---------------------------------------------------------------------------
# Vertex color rules (decision 2026-12-25: rules in script — height + slope)
# ---------------------------------------------------------------------------
def vertex_color(x, z, h, s):
    """Palette color for a vertex at world (x, z), height h, slope s."""
    valley = palette.color("valley")
    grass = palette.color("grass")
    rock = palette.color("rock")
    snow = palette.color("snow")

    # Base: valley -> grass with height
    c = palette.mix(valley, grass, smoothstep(1.0, VALLEY_TOP, h))
    # Rock on steep faces
    c = palette.mix(c, rock, smoothstep(ROCK_SLOPE - ROCK_BLEND, ROCK_SLOPE + ROCK_BLEND, s))
    # Snow on high, not-too-steep ground
    snow_w = smoothstep(SNOW_LINE - SNOW_BLEND, SNOW_LINE + SNOW_BLEND, h) * (
        1.0 - smoothstep(ROCK_SLOPE, ROCK_SLOPE + 0.4, s)
    )
    c = palette.mix(c, snow, snow_w)
    # Lake bed — dark and cold
    if h < 0.0:
        c = palette.mix(valley, rock, 0.35)
    # Subtle deterministic variation so large areas don't look flat
    v = 0.92 + 0.16 * (0.5 + 0.5 * _n(x, z, 0.35, offset=7.3))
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
    """Flat ice disk at the lake surface (world map: Y=-0.5, center (-50,-50))."""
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
