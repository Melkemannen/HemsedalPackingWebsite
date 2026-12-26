"""Stage: landmarks (milestone 2) — classic log cabin + hot chocolate cup.

Self-contained: builds everything from code on an empty factory scene.
Each asset is authored in a LOCAL frame (Blender Z-up, cabin front = -Y)
and parented to an empty placed via the world map (Plans/03 - world-map.md).
World-map coordinates use the three.js convention (+X east, +Y up, +Z north);
conversion happens via lib/coordinates.py. A world-map rotation about Y
equals a Blender rotation about Z (verified 2026-12-25).

Assets (vision brief 2026-12-25, reference: cabin-inTheMountain.png):
  - cabin_log_cabin — classic single-storey log cabin: stone foundation,
    crossed-corner log walls, snow-covered gable roof, stone chimney, warm
    emissive windows (meshes named *_glow — World.tsx gives them an
    emissive material), a door, and a small ledge under the front-right
    window.
  - hot_chocolate_cup — ceramic cup (brown-beige, worn glaze) with a small
    handle, cocoa surface, and stylized steam wisps; stands on the cabin
    ledge ("hot chocolate by the cabin window", vision brief hero shot).

Run directly (debug, no save/export):
  Blender --background --python scripts/landmarks.py
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

from lib import palette, scene_utils  # noqa: E402
from lib.coordinates import to_blender, to_world  # noqa: E402

# ---------------------------------------------------------------------------
# Tunables — artist controls. Edit these, then re-run `npm run build:scene`.
# ---------------------------------------------------------------------------
SEED = 20251225

# Cabin placement (world map: Plans/03 - world-map.md, landmark "cabin").
CABIN_ORIGIN_WORLD = (12.0, 2.7, -8.0)  # world (x, y_up, z); Y = probed ground
CABIN_ROT_Y_DEG = 30.0  # world-map rotation about Y (= Blender Z rotation)

# Cabin dimensions (local frame, meters; front = -Y, up = +Z).
CABIN_WIDTH = 4.0  # X
CABIN_DEPTH = 5.0  # Y
LOG_RADIUS = 0.14
LOG_COURSES = 9  # stacked logs per wall
FOUNDATION_TOP = 0.25  # walls start here; foundation extends below ground
WALL_TOP = FOUNDATION_TOP + LOG_COURSES * 2 * LOG_RADIUS  # ~2.77
RIDGE_Z = 3.95
ROOF_RUN = 2.6  # horizontal ridge->eave
ROOF_RISE = RIDGE_Z - 2.6  # eave height 2.6
ROOF_ANGLE = math.atan2(ROOF_RISE, ROOF_RUN)

# Ledge + cup placement (cabin-local). Ledge sits under the front-right window.
LEDGE_LOCAL = (1.3, -2.64, 1.0)  # plank center; top surface at z = 1.03
CUP_LOCAL = (1.3, -2.64, 1.03)  # cup bottom center on the ledge
CUP_ROT_Z_DEG = 15.0  # slight turn for charm

# Cup dimensions (cup-local, meters; origin at bottom center, up = +Z).
CUP_HEIGHT = 0.09
CUP_RIM_RADIUS = 0.041
COFFEE_Z = 0.062  # cocoa surface height inside the cup
STEAM_HEIGHT = 0.13  # wisps rise this far above the cocoa surface

noise.seed_set(SEED)

# Derived colors (inline mixes of palette tokens — same pattern as terrain.py).
WOOD = palette.color("wood")
WOOD_DARK = palette.mix(WOOD, palette.color("valley"), 0.45)
SNOW = palette.color("snow")
STONE = palette.STONE
GLOW_PANE = palette.mix(palette.color("accent"), SNOW, 0.25)
COCOA = palette.color("cocoa")
COCOA_LIGHT = palette.mix(COCOA, palette.color("ceramic"), 0.35)
CERAMIC = palette.color("ceramic")
ACCENT = palette.color("accent")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _active_object():
    return bpy.context.active_object or bpy.context.view_layer.objects.active


def _move_to_collection(obj, coll):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)


def _paint(obj, color=None, fn=None, variation=0.0, offset=0.0, brightness=1.0):
    """Write the Col vertex-color attribute (POINT/FLOAT_COLOR, linear).

    Either a flat color (with optional deterministic noise variation and
    brightness) or a custom per-vertex function fn(co) -> rgba.
    """
    mesh = obj.data
    attr = scene_utils.set_active_color_attribute(mesh, "Col")
    for i, v in enumerate(mesh.vertices):
        if fn is not None:
            c = fn(v.co)
        else:
            f = brightness
            if variation > 0.0:
                n = noise.noise(v.co * 5.0 + Vector((offset, offset * 1.7, offset * 0.3)))
                f *= 1.0 + variation * n
            c = (color[0] * f, color[1] * f, color[2] * f, 1.0)
        attr.data[i].color = c


def _finish(obj, name, coll, color=None, fn=None, smooth=False, **paint_kw):
    obj.name = name
    _move_to_collection(obj, coll)
    _paint(obj, color=color, fn=fn, **paint_kw)
    if smooth:
        scene_utils.shade_smooth(obj.data)
    return obj


def _add_box(name, dims, loc, coll, color, rot=(0.0, 0.0, 0.0), **paint_kw):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = _active_object()
    obj.scale = dims
    return _finish(obj, name, coll, color=color, **paint_kw)


def _add_cylinder(name, radius, depth, loc, coll, color, rot=(0.0, 0.0, 0.0),
                  vertices=10, **paint_kw):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=depth,
        end_fill_type="NGON", location=loc, rotation=rot,
    )
    obj = _active_object()
    return _finish(obj, name, coll, color=color, smooth=True, **paint_kw)


def _add_ico(name, radius, loc, coll, color, scale=(1.0, 1.0, 1.0), subdiv=1,
             **paint_kw):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=radius, location=loc)
    obj = _active_object()
    obj.scale = scale
    return _finish(obj, name, coll, color=color, smooth=True, **paint_kw)


def _add_torus(name, major_r, minor_r, loc, coll, color, rot=(0.0, 0.0, 0.0),
               **paint_kw):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=12, minor_segments=6, mode="MAJOR_MINOR",
        major_radius=major_r, minor_radius=minor_r, location=loc, rotation=rot,
    )
    obj = _active_object()
    return _finish(obj, name, coll, color=color, smooth=True, **paint_kw)


def _new_empty(name, coll, loc=(0.0, 0.0, 0.0), rot_z_deg=0.0):
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_size = 0.5
    coll.objects.link(empty)
    empty.location = loc
    empty.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    return empty


def _parent_to(obj, empty):
    """Parent keeping the child's local coords in the parent's frame
    (matrix_parent_inverse stays identity — local-frame authoring)."""
    obj.parent = empty


def _new_mesh_object(name, verts, faces, coll):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return obj


# ---------------------------------------------------------------------------
# Cabin — classic log cabin (reference: cabin-inTheMountain.png)
# ---------------------------------------------------------------------------
def build_cabin(coll):
    origin = to_blender(*CABIN_ORIGIN_WORLD)
    cabin = _new_empty("cabin_log_cabin", coll, loc=origin, rot_z_deg=CABIN_ROT_Y_DEG)
    parts = []

    # Stone foundation — extends below ground so slopes never show a gap.
    parts.append(_add_box(
        "cabin_foundation", (CABIN_WIDTH + 0.3, CABIN_DEPTH + 0.3, 0.85),
        (0.0, 0.0, FOUNDATION_TOP - 0.425), coll, STONE, variation=0.10, offset=1.0,
    ))

    # Log walls — 4 walls x LOG_COURSES, crossed protruding ends at corners
    # (X-logs long on even courses, Y-logs long on odd courses).
    half_w, half_d = CABIN_WIDTH / 2.0, CABIN_DEPTH / 2.0
    for i in range(LOG_COURSES):
        z = FOUNDATION_TOP + LOG_RADIUS + i * 2 * LOG_RADIUS
        bright = 0.85 + 0.3 * (0.5 + 0.5 * noise.noise(Vector((i * 3.7, 1.1, 2.2))))
        long_x = (i % 2 == 0)
        len_x = CABIN_WIDTH + (0.6 if long_x else 0.0)
        len_y = CABIN_DEPTH + (0.0 if long_x else 0.6)
        for side, sy in (("f", -1.0), ("b", 1.0)):
            parts.append(_add_cylinder(
                f"cabin_log_x_{i}{side}", LOG_RADIUS, len_x,
                (0.0, sy * (half_d - LOG_RADIUS), z), coll, WOOD,
                rot=(0.0, math.pi / 2.0, 0.0), brightness=bright,
                variation=0.06, offset=i * 7.3 + sy,
            ))
        for side, sx in (("l", -1.0), ("r", 1.0)):
            parts.append(_add_cylinder(
                f"cabin_log_y_{i}{side}", LOG_RADIUS, len_y,
                (sx * (half_w - LOG_RADIUS), 0.0, z), coll, WOOD,
                rot=(math.pi / 2.0, 0.0, 0.0), brightness=bright,
                variation=0.06, offset=i * 5.1 + sx * 2.0,
            ))

    # Gable infill — shrinking logs on front/back above the wall top.
    for gi, (glen, gz) in enumerate(zip((3.2, 2.4, 1.5, 0.7),
                                        (2.91, 3.19, 3.47, 3.75))):
        for side, sy in (("f", -1.0), ("b", 1.0)):
            parts.append(_add_cylinder(
                f"cabin_gable_{gi}{side}", LOG_RADIUS, glen,
                (0.0, sy * (half_d - LOG_RADIUS), gz), coll, WOOD,
                rot=(0.0, math.pi / 2.0, 0.0), brightness=0.9,
                variation=0.06, offset=40.0 + gi * 3.0 + sy,
            ))

    # Ridge beam along Y.
    parts.append(_add_cylinder(
        "cabin_ridge", 0.12, CABIN_DEPTH + 0.8, (0.0, 0.0, RIDGE_Z - 0.03),
        coll, WOOD_DARK, rot=(math.pi / 2.0, 0.0, 0.0),
    ))

    # Roof — two slanted slabs (dark wood) with snow slabs on top.
    slope_len = math.sqrt(ROOF_RUN ** 2 + ROOF_RISE ** 2) + 0.05
    mid_x, mid_z = ROOF_RUN / 2.0, (RIDGE_Z + 2.6) / 2.0
    for side, sx in (("r", 1.0), ("l", -1.0)):
        rot_y = sx * ROOF_ANGLE
        parts.append(_add_box(
            f"cabin_roof_{side}", (slope_len, CABIN_DEPTH + 0.8, 0.08),
            (sx * mid_x, 0.0, mid_z), coll, WOOD_DARK, rot=(0.0, rot_y, 0.0),
        ))
        parts.append(_add_box(
            f"cabin_roof_snow_{side}", (slope_len + 0.05, CABIN_DEPTH + 0.9, 0.10),
            (sx * mid_x, 0.0, mid_z + 0.09), coll, SNOW, rot=(0.0, rot_y, 0.0),
            variation=0.05, offset=60.0 + sx,
        ))

    # Snow lumps along the eaves and ridge.
    for li, (lx, ly, lz, lr) in enumerate((
        (2.45, -1.8, 2.72, 0.22), (2.5, 0.9, 2.68, 0.26), (-2.45, -0.6, 2.72, 0.24),
        (-2.5, 1.9, 2.66, 0.20), (0.0, -2.6, 4.02, 0.20), (0.15, 2.4, 4.0, 0.18),
    )):
        parts.append(_add_ico(
            f"cabin_snow_lump_{li}", lr, (lx, ly, lz), coll, SNOW,
            scale=(1.2, 1.0, 0.55), variation=0.05, offset=70.0 + li,
        ))

    # Door (front wall, centered) with frame and an amber handle.
    parts.append(_add_box(
        "cabin_door", (0.95, 0.10, 1.9), (0.0, -half_d - 0.02, 1.2),
        coll, WOOD_DARK, variation=0.05, offset=80.0,
    ))
    for pi, px in (("l", -0.52), ("r", 0.52)):
        parts.append(_add_box(
            f"cabin_door_frame_{pi}", (0.08, 0.12, 2.0), (px, -half_d - 0.05, 1.25),
            coll, WOOD,
        ))
    parts.append(_add_box(
        "cabin_door_lintel", (1.12, 0.12, 0.08), (0.0, -half_d - 0.05, 2.29),
        coll, WOOD,
    ))
    parts.append(_add_ico(
        "cabin_door_handle", 0.03, (0.35, -half_d - 0.09, 1.1), coll, ACCENT,
    ))

    # Windows — glow panes (named *_glow for the emissive material in
    # World.tsx) with dark frames and mullions. Front: two, flanking the door.
    def window(prefix, pane_dims, pane_loc, frame_axis):
        parts.append(_add_box(
            f"{prefix}_glow", pane_dims, pane_loc, coll, GLOW_PANE,
        ))
        px, py, pz = pane_loc
        w, h = (pane_dims[0], pane_dims[2]) if frame_axis == "x" else (pane_dims[1], pane_dims[2])
        fw = 0.07
        if frame_axis == "x":
            parts.append(_add_box(f"{prefix}_frame_t", (w + 2 * fw, 0.07, fw),
                                  (px, py - 0.02, pz + h / 2 + fw / 2), coll, WOOD_DARK))
            parts.append(_add_box(f"{prefix}_frame_b", (w + 2 * fw, 0.07, fw),
                                  (px, py - 0.02, pz - h / 2 - fw / 2), coll, WOOD_DARK))
            parts.append(_add_box(f"{prefix}_frame_l", (fw, 0.07, h),
                                  (px - w / 2 - fw / 2, py - 0.02, pz), coll, WOOD_DARK))
            parts.append(_add_box(f"{prefix}_frame_r", (fw, 0.07, h),
                                  (px + w / 2 + fw / 2, py - 0.02, pz), coll, WOOD_DARK))
            parts.append(_add_box(f"{prefix}_mullion_v", (0.035, 0.06, h),
                                  (px, py - 0.03, pz), coll, WOOD_DARK))
            parts.append(_add_box(f"{prefix}_mullion_h", (w, 0.06, 0.035),
                                  (px, py - 0.03, pz), coll, WOOD_DARK))
        else:
            parts.append(_add_box(f"{prefix}_frame_t", (0.07, w + 2 * fw, fw),
                                  (px + (0.02 if px > 0 else -0.02), py, pz + h / 2 + fw / 2),
                                  coll, WOOD_DARK))
            parts.append(_add_box(f"{prefix}_frame_b", (0.07, w + 2 * fw, fw),
                                  (px + (0.02 if px > 0 else -0.02), py, pz - h / 2 - fw / 2),
                                  coll, WOOD_DARK))
            parts.append(_add_box(f"{prefix}_frame_l", (0.07, fw, h),
                                  (px + (0.02 if px > 0 else -0.02), py - w / 2 - fw / 2, pz),
                                  coll, WOOD_DARK))
            parts.append(_add_box(f"{prefix}_frame_r", (0.07, fw, h),
                                  (px + (0.02 if px > 0 else -0.02), py + w / 2 + fw / 2, pz),
                                  coll, WOOD_DARK))

    window("cabin_window_front_l", (0.7, 0.05, 0.9), (-1.3, -half_d - 0.03, 1.5), "x")
    window("cabin_window_front_r", (0.7, 0.05, 0.9), (1.3, -half_d - 0.03, 1.5), "x")
    window("cabin_window_side_l", (0.05, 0.6, 0.8), (-half_w - 0.03, 0.5, 1.5), "y")
    window("cabin_window_side_r", (0.05, 0.6, 0.8), (half_w + 0.03, 0.5, 1.5), "y")

    # Stone chimney poking through the left roof slab, with cap + snow cap.
    parts.append(_add_box(
        "cabin_chimney", (0.5, 0.5, 1.7), (-1.2, 0.8, 3.0), coll, STONE,
        variation=0.12, offset=90.0,
    ))
    parts.append(_add_box(
        "cabin_chimney_cap", (0.62, 0.62, 0.10), (-1.2, 0.8, 3.90), coll, STONE,
    ))
    parts.append(_add_box(
        "cabin_chimney_snow", (0.56, 0.56, 0.07), (-1.2, 0.8, 3.975), coll, SNOW,
    ))

    # Ledge under the front-right window — the hot chocolate spot.
    lx, ly, lz = LEDGE_LOCAL
    parts.append(_add_box(
        "cabin_ledge", (0.55, 0.28, 0.06), (lx, ly, lz), coll, WOOD,
        variation=0.05, offset=95.0,
    ))
    for bi, bx in (("l", lx - 0.20), ("r", lx + 0.20)):
        parts.append(_add_box(
            f"cabin_ledge_bracket_{bi}", (0.05, 0.20, 0.18), (bx, ly + 0.04, lz - 0.12),
            coll, WOOD_DARK,
        ))

    # Snow drifts against the walls.
    for di, (dx, dy, dz, dr) in enumerate((
        (0.8, -half_d - 0.25, 0.30, 0.55), (-1.5, -half_d - 0.20, 0.28, 0.50),
        (half_w + 0.25, 0.8, 0.28, 0.50),
    )):
        parts.append(_add_ico(
            f"cabin_drift_{di}", dr, (dx, dy, dz), coll, SNOW,
            scale=(1.2, 0.8, 0.28), variation=0.05, offset=100.0 + di,
        ))

    for p in parts:
        _parent_to(p, cabin)
    return cabin


# ---------------------------------------------------------------------------
# Hot chocolate cup — ceramic, worn glaze, cocoa surface, steam wisps
# ---------------------------------------------------------------------------
def _ceramic_color(co):
    """Brown-beige ceramic with wear: darker rubbed patches, lighter worn
    rim, shadowed foot."""
    n = noise.noise(co * 45.0 + Vector((3.1, 7.7, 1.3)))
    c = CERAMIC
    if n > 0.2:
        t = min(1.0, (n - 0.2) * 1.6) * 0.5
        c = palette.mix(c, palette.mix(CERAMIC, WOOD, 0.5), t)
    if co.z > CUP_HEIGHT - 0.005:
        c = palette.mix(c, palette.CERAMIC_WEAR, 0.55)
    if co.z < 0.006:
        c = palette.mix(c, WOOD, 0.35)
    return c


def _coffee_color(co):
    """Cocoa surface with a lighter crema swirl toward the center."""
    d = min(1.0, math.sqrt(co.x * co.x + co.y * co.y) / 0.0355)
    n = 0.5 + 0.5 * noise.noise(co * 60.0 + Vector((5.0, 2.0, 9.0)))
    t = min(1.0, (1.0 - d) * 0.45 + n * 0.2)
    return palette.mix(COCOA, COCOA_LIGHT, t)


def _steam_color(co):
    """Near-white steam, brightening slightly toward the top."""
    t = max(0.0, min(1.0, (co.z - COFFEE_Z) / STEAM_HEIGHT))
    c = palette.mix(palette.STEAM, SNOW, t * 0.4)
    n = noise.noise(co * 80.0 + Vector((1.0, 4.0, 2.0)))
    f = 1.0 + 0.06 * n
    return (c[0] * f, c[1] * f, c[2] * f, 1.0)


def _lathe(name, profile, segments, coll, fn):
    """Surface of revolution around Z from a (radius, z) profile."""
    verts, faces = [], []
    for r, z in profile:
        for k in range(segments):
            a = 2.0 * math.pi * k / segments
            verts.append((r * math.cos(a), r * math.sin(a), z))
    rings = len(profile)
    for i in range(rings - 1):
        for k in range(segments):
            k2 = (k + 1) % segments
            faces.append((i * segments + k, i * segments + k2,
                          (i + 1) * segments + k2, (i + 1) * segments + k))
    obj = _new_mesh_object(name, verts, faces, coll)
    _paint(obj, fn=fn)
    scene_utils.shade_smooth(obj.data)
    return obj


def _disk(name, radius, z, segments, coll, fn):
    verts = [(0.0, 0.0, z)]
    for k in range(segments):
        a = 2.0 * math.pi * k / segments
        verts.append((radius * math.cos(a), radius * math.sin(a), z))
    faces = [(0, 1 + k, 1 + (k + 1) % segments) for k in range(segments)]
    obj = _new_mesh_object(name, verts, faces, coll)
    _paint(obj, fn=fn)
    return obj


def _steam_wisp(name, phase, facing, coll):
    """A tapered ribbon rising from the cocoa surface with a gentle sway."""
    segs = 7
    verts, faces = [], []
    bx = 0.008 * math.cos(phase)
    by = 0.008 * math.sin(phase)
    dirx, diry = math.cos(facing), math.sin(facing)
    for i in range(segs):
        t = i / (segs - 1)
        z = COFFEE_Z + t * STEAM_HEIGHT
        sx = bx + 0.012 * math.sin(t * 4.0 + phase)
        sy = by + 0.008 * math.sin(t * 3.0 + phase * 1.7)
        w = 0.010 * (1.0 - t) + 0.001
        verts.append((sx - dirx * w / 2.0, sy - diry * w / 2.0, z))
        verts.append((sx + dirx * w / 2.0, sy + diry * w / 2.0, z))
    for i in range(segs - 1):
        a, b = 2 * i, 2 * i + 1
        faces.append((a, b, b + 2, a + 2))
    obj = _new_mesh_object(name, verts, faces, coll)
    _paint(obj, fn=_steam_color)
    scene_utils.shade_smooth(obj.data)
    return obj


def build_cup(cabin, coll):
    cup = _new_empty("hot_chocolate_cup", coll, loc=CUP_LOCAL, rot_z_deg=CUP_ROT_Z_DEG)
    _parent_to(cup, cabin)
    parts = []

    # Cup body — lathe profile: outer wall up, over the rim, inner wall down.
    profile = [
        (0.026, 0.000), (0.032, 0.004), (0.037, 0.020), (0.040, 0.045),
        (0.041, 0.075), (CUP_RIM_RADIUS, CUP_HEIGHT),
        (0.037, CUP_HEIGHT), (0.036, 0.075), (0.034, 0.045),
        (0.030, 0.018), (0.026, 0.010),
    ]
    parts.append(_lathe("cup_body", profile, 20, coll, _ceramic_color))
    # Bottom caps (outer + inner) so the cup is solid from every angle.
    parts.append(_disk("cup_bottom_outer", 0.026, 0.0, 20, coll,
                       lambda co: palette.mix(CERAMIC, WOOD, 0.35)))
    parts.append(_disk("cup_bottom_inner", 0.026, 0.010, 20, coll, _ceramic_color))
    # Cocoa surface just below the rim.
    parts.append(_disk("cup_coffee", 0.0355, COFFEE_Z, 20, coll, _coffee_color))
    # Small handle — half-embedded torus on the +X side.
    parts.append(_add_torus(
        "cup_handle", 0.020, 0.0055, (0.045, 0.0, 0.045), coll, CERAMIC,
        rot=(math.pi / 2.0, 0.0, 0.0), fn=_ceramic_color,
    ))
    # Steam wisps — three tapered ribbons at different facings.
    for wi, (phase, facing) in enumerate(((0.0, 0.0), (2.1, math.pi / 3.0),
                                          (4.2, 2.0 * math.pi / 3.0))):
        parts.append(_steam_wisp(f"cup_steam_{wi + 1}", phase, facing, coll))

    for p in parts:
        _parent_to(p, cup)

    bpy.context.view_layer.update()
    t = cup.matrix_world.translation
    wx, wy, wz = to_world(t.x, t.y, t.z)
    print(f"hot_chocolate_cup world position: [{wx:.2f}, {wy:.2f}, {wz:.2f}]")
    return cup


# ---------------------------------------------------------------------------
# Stage entry point
# ---------------------------------------------------------------------------
def build():
    coll = scene_utils.ensure_collection("Landmarks")
    cabin = build_cabin(coll)
    build_cup(cabin, coll)
    # Simple material so meshes export cleanly; World.tsx overrides materials
    # in the browser anyway (vertex colors carry the palette).
    mat = bpy.data.materials.get("vertex_color")
    if mat is None:
        mat = bpy.data.materials.new("vertex_color")
        mat.use_nodes = True
    for obj in coll.objects:
        if obj.type == "MESH":
            obj.data.materials.append(mat)
    bpy.context.view_layer.update()
    t = cabin.matrix_world.translation
    wx, wy, wz = to_world(t.x, t.y, t.z)
    print(f"cabin_log_cabin world origin: [{wx:.2f}, {wy:.2f}, {wz:.2f}]")


if __name__ == "__main__":
    # Direct run: build this stage only, print stats — no save, no export.
    scene_utils.reset_scene()
    build()
    scene_utils.print_scene_stats()
