"""Save the .blend and export the raw .glb.

Export settings verified against Blender 5.3.1's exporter (2026-12-25).
Optimization (Draco) into public/models/ is done by the npm script
with gltf-transform — not here.
"""

import os

import bpy

from . import paths


def save_blend() -> None:
    bpy.ops.wm.save_as_mainfile(filepath=paths.BLEND_PATH)
    print(f"Saved {paths.BLEND_PATH}")


def export_raw_glb() -> None:
    os.makedirs(paths.EXPORT_DIR, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=paths.RAW_GLB_PATH,
        export_format="GLB",
        export_yup=True,
        export_apply=True,  # apply modifiers
        export_cameras=False,
        export_lights=False,
        export_vertex_color="ACTIVE",  # vertex colors carry the palette
    )
    print(f"Exported {paths.RAW_GLB_PATH}")
