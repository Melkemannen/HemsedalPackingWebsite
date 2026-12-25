"""Shared Blender scene helpers."""

import bpy


def reset_scene() -> None:
    """Factory settings with an empty scene — the self-contained start point."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def ensure_collection(name: str):
    """Get or create a top-level collection linked to the scene."""
    coll = bpy.data.collections.get(name)
    if coll is None:
        coll = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(coll)
    return coll


def set_active_color_attribute(mesh, name: str = "Col"):
    """Create (or get) a POINT/FLOAT_COLOR attribute and make it active.

    FLOAT_COLOR stores linear values — convert sRGB hex first (lib/palette).
    The glTF exporter with export_vertex_color='ACTIVE' exports this attribute
    as COLOR_0.
    """
    attr = mesh.color_attributes.get(name)
    if attr is None:
        attr = mesh.color_attributes.new(name=name, type="FLOAT_COLOR", domain="POINT")
    try:
        mesh.color_attributes.active_color = attr
    except Exception:
        pass
    try:
        mesh.color_attributes.render_color_index = mesh.color_attributes.find(name)
    except Exception:
        pass
    return attr


def shade_smooth(mesh) -> None:
    for poly in mesh.polygons:
        poly.use_smooth = True


def print_scene_stats() -> None:
    """Print per-mesh triangle counts and totals. Errors fail the run."""
    total_tris = 0
    mesh_count = 0
    print("--- Scene stats ---")
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue
        mesh = obj.data
        mesh.calc_loop_triangles()
        tris = len(mesh.loop_triangles)
        total_tris += tris
        mesh_count += 1
        print(f"  {obj.name}: {tris} tris, {len(mesh.vertices)} verts")
    print(f"  TOTAL: {total_tris} tris across {mesh_count} meshes")
    print("-------------------")
