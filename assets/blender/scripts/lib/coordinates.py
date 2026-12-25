"""World <-> Blender coordinate conversion.

The world map (Plans/03 - world-map.md) uses three.js/glTF conventions:
+X east, +Y up, +Z north. Blender is natively Z-up; the glTF exporter
(export_yup=True) converts Blender (x, y, z) -> glTF (x, z, -y).

Therefore:  world (x, y_up, z)  ==  Blender (x, -z, y_up)

Always convert with these helpers — never hand-translate coordinates.
"""


def to_blender(x: float, y_up: float, z: float) -> tuple:
    """World-map coordinates (three.js convention) -> Blender coordinates."""
    return (x, -z, y_up)


def to_world(bx: float, by: float, bz: float) -> tuple:
    """Blender coordinates -> world-map coordinates (three.js convention)."""
    return (bx, bz, -by)
